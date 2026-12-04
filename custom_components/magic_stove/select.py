"""Menus déroulants : débit cible (1-5) et mode Auto / Manuel (écrivent config.txt)."""

from homeassistant.components.select import SelectEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, device_info
from .decoder import MODES, POWER_OPTIONS
from .transport import send_mode, send_power


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([DebitSelect(hass, entry, data),
                        ModeSelect(hass, entry, data)])


class _StoveSelect(CoordinatorEntity, SelectEntity):
    _attr_has_entity_name = True
    _key = None
    _suffix = None

    def __init__(self, hass, entry, data):
        super().__init__(data["coordinator"])
        self._hass = hass
        self._sid = data["stove_id"]
        self._cred = data["credentials"]
        self._attr_unique_id = "%s_%s" % (self._sid, self._suffix)
        self._attr_device_info = device_info(self._sid, entry.title)

    @property
    def current_option(self):
        value = (self.coordinator.data or {}).get(self._key)
        value = None if value is None else str(value)
        return value if value in self._attr_options else None

    async def async_select_option(self, option):
        if option not in self._attr_options:
            raise ValueError("option inconnue: %s" % option)
        await self._hass.async_add_executor_job(
            self._send, self._cred, self._sid, option
        )
        await self.coordinator.async_request_refresh()


class DebitSelect(_StoveSelect):
    """Débit cible : rien n'est écrit si le poêle est déjà à ce débit."""

    _attr_name = "Debit cible"
    _attr_icon = "mdi:fire"
    _attr_options = POWER_OPTIONS
    _key = "power"
    _suffix = "debit_select"

    @staticmethod
    def _send(cred, sid, option):
        send_power(cred, sid, int(option))


class ModeSelect(_StoveSelect):
    _attr_name = "Mode"
    _attr_icon = "mdi:thermostat-auto"
    _attr_options = [MODES[0], MODES[1]]
    _key = "mode"
    _suffix = "mode_set"

    @staticmethod
    def _send(cred, sid, option):
        send_mode(cred, sid, option)
