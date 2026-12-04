"""Réglages consigne et débit (écrivent config.txt)."""

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import UnitOfTemperature
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, device_info
from .transport import send_power, send_setpoint


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ConsigneNumber(hass, entry, data),
                        DebitNumber(hass, entry, data)])


class _StoveNumber(CoordinatorEntity, NumberEntity):
    _attr_has_entity_name = True
    _key = None
    _suffix = None
    _sender = None

    def __init__(self, hass, entry, data):
        super().__init__(data["coordinator"])
        self._hass = hass
        self._sid = data["stove_id"]
        self._cred = data["credentials"]
        self._attr_unique_id = "%s_%s" % (self._sid, self._suffix)
        self._attr_device_info = device_info(self._sid, entry.title)

    @property
    def native_value(self):
        return (self.coordinator.data or {}).get(self._key)

    async def async_set_native_value(self, value):
        await self._hass.async_add_executor_job(
            type(self)._sender, self._cred, self._sid, value
        )
        await self.coordinator.async_request_refresh()


class ConsigneNumber(_StoveNumber):
    _attr_name = "Consigne cible"
    _attr_native_min_value = 5
    _attr_native_max_value = 35
    _attr_native_step = 1
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_mode = NumberMode.SLIDER
    _attr_icon = "mdi:thermometer"
    _key = "setpoint"
    _suffix = "consigne_set"
    _sender = staticmethod(send_setpoint)


class DebitNumber(_StoveNumber):
    _attr_name = "Debit cible"
    _attr_native_min_value = 1
    _attr_native_max_value = 5
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX
    _attr_icon = "mdi:fire"
    _key = "power"
    _suffix = "debit_set"
    _sender = staticmethod(send_power)
