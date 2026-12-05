"""Boutons Allumer / Éteindre (config.txt champ 6 = 1 / 0)."""

import logging

from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, device_info
from .transport import send_on_off

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([OnOffButton(hass, entry, data, True),
                        OnOffButton(hass, entry, data, False)])


class OnOffButton(CoordinatorEntity, ButtonEntity):
    """Rien n'est envoyé si le poêle est déjà dans l'état demandé."""

    _attr_has_entity_name = True

    def __init__(self, hass, entry, data, on):
        super().__init__(data["coordinator"])
        self._hass = hass
        self._sid = data["stove_id"]
        self._cred = data["credentials"]
        self._on = on
        self._attr_name = "Allumer" if on else "Eteindre"
        self._attr_icon = "mdi:power-on" if on else "mdi:power-off"
        self._attr_unique_id = "%s_%s" % (self._sid, "allumer" if on else "eteindre")
        self._attr_device_info = device_info(self._sid, entry.title)

    async def async_press(self):
        sent = await self._hass.async_add_executor_job(
            send_on_off, self._cred, self._sid, self._on
        )
        if sent is None:
            _LOGGER.info("%s : poêle déjà dans cet état, rien envoyé", self._attr_name)
        await self.coordinator.async_request_refresh()
