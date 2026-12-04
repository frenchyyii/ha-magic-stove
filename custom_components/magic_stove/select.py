"""Sélection du mode Auto / Manuel (écrit config.txt)."""

from homeassistant.components.select import SelectEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, device_info
from .decoder import MODES
from .transport import send_mode


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ModeSelect(hass, entry, data)])


class ModeSelect(CoordinatorEntity, SelectEntity):
    _attr_has_entity_name = True
    _attr_name = "Mode"
    _attr_icon = "mdi:thermostat-auto"
    _attr_options = [MODES[0], MODES[1]]

    def __init__(self, hass, entry, data):
        super().__init__(data["coordinator"])
        self._hass = hass
        self._sid = data["stove_id"]
        self._cred = data["credentials"]
        self._attr_unique_id = "%s_mode_set" % self._sid
        self._attr_device_info = device_info(self._sid, entry.title)

    @property
    def current_option(self):
        mode = (self.coordinator.data or {}).get("mode")
        return mode if mode in self._attr_options else None

    async def async_select_option(self, option):
        await self._hass.async_add_executor_job(
            send_mode, self._cred, self._sid, option
        )
        await self.coordinator.async_request_refresh()
