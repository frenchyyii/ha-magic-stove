"""Capteurs binaires : en marche, allumé, défaut actif, commande en attente."""

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass, BinarySensorEntity,
)
from homeassistant.const import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, device_info

# key, name, device_class, icon, category
BINARY_SENSORS = [
    ("running", "En marche", BinarySensorDeviceClass.RUNNING, "mdi:fire", None),
    ("switched_on", "Allume", BinarySensorDeviceClass.POWER, "mdi:power", None),
    ("error_active", "Defaut actif", BinarySensorDeviceClass.PROBLEM, None, None),
    ("command_pending", "Commande en attente", None, "mdi:timer-sand",
     EntityCategory.DIAGNOSTIC),
]


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    co, sid = data["coordinator"], data["stove_id"]
    async_add_entities([StoveBinary(co, entry, sid, *s) for s in BINARY_SENSORS])


class StoveBinary(CoordinatorEntity, BinarySensorEntity):
    _attr_has_entity_name = True

    def __init__(self, co, entry, sid, key, name, dev, icon, cat):
        super().__init__(co)
        self.key = key
        self._attr_name = name
        self._attr_device_class = dev
        self._attr_entity_category = cat
        if icon:
            self._attr_icon = icon
        self._attr_unique_id = "%s_%s" % (sid, key)
        self._attr_device_info = device_info(sid, entry.title)

    @property
    def is_on(self):
        return (self.coordinator.data or {}).get(self.key)
