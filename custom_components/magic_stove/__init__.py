"""Magic Stove - intégration Home Assistant pour poêles Brahma BTouchPellet (Bestove)."""

from datetime import timedelta
from pathlib import Path
import logging

from homeassistant.const import Platform
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CREDENTIALS_FILE, DOMAIN
from .decoder import decode
from .transport import fetch

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.NUMBER]


async def async_setup_entry(hass, entry):
    stove_id = entry.data["stove_id"]
    interval = int(entry.data["interval"])
    credentials = Path(hass.config.path(CREDENTIALS_FILE))

    def read():
        realtime, config = fetch(credentials, stove_id)
        return decode(realtime, config, stove_id)

    async def update():
        try:
            return await hass.async_add_executor_job(read)
        except Exception as exc:
            raise UpdateFailed("Telemetry error: %s" % type(exc).__name__) from exc

    coordinator = DataUpdateCoordinator(
        hass, _LOGGER, name=entry.title, update_method=update,
        update_interval=timedelta(seconds=interval),
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "coordinator": coordinator,
        "stove_id": stove_id,
        "credentials": credentials,
    }
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    return ok
