"""Constantes partagées."""

from homeassistant.helpers.device_registry import DeviceInfo

DOMAIN = "magic_stove"
CREDENTIALS_FILE = "magic_stove_ftp.json"


def device_info(stove_id, title):
    return DeviceInfo(
        identifiers={(DOMAIN, stove_id)}, name=title,
        manufacturer="Brahma", model="BTouchPellet",
    )
