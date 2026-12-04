"""Send SvitloBot signals from Home Assistant."""
import asyncio
from datetime import timedelta
from hashlib import sha256
import logging
from time import monotonic

from aiohttp import ClientError, ClientTimeout
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval

from .const import DELAY, ENTITIES, KEY, VERSION
from .monitor import Monitor

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry):
    entities = entry.data[ENTITIES]
    monitor = Monitor(entry.data[DELAY])
    session = async_get_clientsession(hass)
    device_id = sha256(entry.entry_id.encode()).hexdigest()[:8]
    params = {"channel_key": entry.data[KEY], "device": f"ha-{device_id}",
              "model": "Home Assistant", "app": VERSION}
    request_lock = asyncio.Lock()
    running = True

    @callback
    def observe(_event=None):
        states = [hass.states.get(entity) for entity in entities]
        previous_start = monitor.missing_since
        became_available = monitor.observe([
            state.state if state and not state.attributes.get("restored") else None
            for state in states
        ], monotonic())
        if became_available:
            entry.async_create_background_task(hass, tick(), "SvitloBot power available")
        if previous_start is None and monitor.missing_since is not None:
            _LOGGER.debug("All monitored entities unavailable. Outage delay: %s min", entry.data[DELAY])

    async def tick(_time=None):
        async with request_lock:
            if not running:
                return
            now = monotonic()
            action = monitor.due(now)
            if action is None:
                return
            monitor.next_request = now + 60
            try:
                _LOGGER.debug("Sending %s", action)
                async with session.get(
                    f"https://api.svitlobot.in.ua/{action}", params=params,
                    allow_redirects=False, timeout=ClientTimeout(total=10),
                ) as response:
                    if response.status in (200, 202):
                        _LOGGER.debug("SvitloBot accepted %s (HTTP %s)", action, response.status)
                        if action == "channelPingOff" and monitor.confirmed is False:
                            monitor.off_sent = True
                    else:
                        _LOGGER.warning("SvitloBot %s returned HTTP %s", action, response.status)
                        retry = response.headers.get("Retry-After", "")
                        if retry.isascii() and retry.isdigit() and len(retry) < 10:
                            monitor.retry_after = monotonic() + int(retry)
            except (ClientError, asyncio.TimeoutError):
                _LOGGER.warning("Could not reach SvitloBot for %s", action)

    @callback
    def stop():
        nonlocal running
        running = False

    @callback
    def start(_event=None):
        if running:
            entry.async_on_unload(async_track_state_change_event(hass, entities, observe))
            observe()
            entry.async_on_unload(async_track_time_interval(hass, tick, timedelta(seconds=5)))

    entry.async_on_unload(stop)
    if hass.is_running:
        start()
    else:
        entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, start))
    return True


async def async_unload_entry(hass, entry):
    return True
