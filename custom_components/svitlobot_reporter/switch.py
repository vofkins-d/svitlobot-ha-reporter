"""Pause or resume reporting to SvitloBot."""
import logging

from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.dispatcher import async_dispatcher_send

from .const import STATUS_REPORTING
from .entity import ReporterEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([StatusReporting(entry)])


class StatusReporting(ReporterEntity, SwitchEntity):
    def __init__(self, entry):
        super().__init__(entry, "switch", STATUS_REPORTING)
        self._entry = entry

    @property
    def is_on(self):
        return self.monitor.reporting

    async def async_turn_on(self, **kwargs):
        self._set_reporting(True)

    async def async_turn_off(self, **kwargs):
        self._set_reporting(False)

    def _set_reporting(self, enabled):
        if enabled == self.is_on:
            return
        self.hass.config_entries.async_update_entry(
            self._entry, options={**self._entry.options, STATUS_REPORTING: enabled}
        )
        self.monitor.set_reporting(enabled)
        self.async_write_ha_state()
        _LOGGER.info("SvitloBot status reporting %s", "resumed" if enabled else "paused")
        if enabled:
            async_dispatcher_send(self.hass, f"{self.signal}_resume")
