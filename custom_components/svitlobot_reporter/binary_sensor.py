"""Local grid power state."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity

from .entity import ReporterEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([GridPower(entry, "binary_sensor", "grid_power")])


class GridPower(ReporterEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.POWER

    @property
    def is_on(self):
        return self.monitor.confirmed
