"""Capteurs (télémétrie en lecture seule)."""

from homeassistant.components.sensor import (
    SensorDeviceClass, SensorEntity, SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfTemperature
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, device_info
from . import livret

# key, name, unit, device_class, state_class, icon, category
SENSORS = [
    ("ambient", "Temperature ambiante", UnitOfTemperature.CELSIUS,
     SensorDeviceClass.TEMPERATURE, SensorStateClass.MEASUREMENT, None, None),
    ("setpoint", "Consigne", UnitOfTemperature.CELSIUS,
     SensorDeviceClass.TEMPERATURE, SensorStateClass.MEASUREMENT, None, None),
    ("power", "Debit pellet", None, None, SensorStateClass.MEASUREMENT, "mdi:fire", None),
    ("state", "Etat", None, None, None, "mdi:stove", None),
    ("mode", "Mode actuel", None, None, None, "mdi:thermostat-auto", None),
    ("error_code", "Defaut", None, None, None, "mdi:alert-circle", None),
    ("error_text", "Defaut explication", None, None, None, "mdi:book-alert", None),
    ("state_code", "Code etat", None, None, None, "mdi:numeric",
     EntityCategory.DIAGNOSTIC),
]


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    co, sid = data["coordinator"], data["stove_id"]
    async_add_entities([StoveSensor(co, entry, sid, *spec) for spec in SENSORS])


class StoveSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, co, entry, sid, key, name, unit, dev, stt, icon, cat):
        super().__init__(co)
        self.key = key
        self._attr_name = name
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = dev
        self._attr_state_class = stt
        self._attr_entity_category = cat
        if icon:
            self._attr_icon = icon
        self._attr_unique_id = "%s_%s" % (sid, key)
        self._attr_device_info = device_info(sid, entry.title)

    @property
    def native_value(self):
        data = self.coordinator.data or {}
        if self.key == "error_text":
            return livret.error_summary(data.get("error_raw")) if data else None
        return data.get(self.key)

    @property
    def extra_state_attributes(self):
        """Explications du livret : défaut (fiche, solutions) et icône de l'état."""
        data = self.coordinator.data or {}
        if not data:
            return None
        if self.key in ("error_code", "error_text"):
            return livret.error_info(data.get("error_raw"))
        if self.key == "state":
            icon = livret.state_icon(data.get("state"))
            if icon:
                return {"icone_livret": icon["nom"] or icon["symbole"],
                        "signification": icon["description"],
                        "fiche": livret.PAGE_URL + "#icones"}
        return None
