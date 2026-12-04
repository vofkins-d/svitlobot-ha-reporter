"""Reporter availability and request diagnostics."""
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import EntityCategory

from .entity import ReporterEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([
        AvailableDevices(entry, "sensor", "available_devices"),
        LastSuccessfulPing(entry, "sensor", "last_successful_ping"),
    ])


class AvailableDevices(ReporterEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self):
        return self.monitor.available_devices

    @property
    def extra_state_attributes(self):
        return {"total_devices": self.monitor.total_devices}


class LastSuccessfulPing(ReporterEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self):
        return self.monitor.last_success

    @property
    def extra_state_attributes(self):
        return self.monitor.last_response
