"""Constantes partagées."""

from homeassistant.helpers.device_registry import DeviceInfo

DOMAIN = "magic_stove"
CREDENTIALS_FILE = "magic_stove_ftp.json"
# Bouton « Visiter » de la carte de l'appareil : ouvre l'onglet du livret
# (même chemin que livret.PANEL_PATH, sans import pour éviter un cycle).
LIVRET_LINK = "homeassistant://poele-livret"


def device_info(stove_id, title):
    return DeviceInfo(
        identifiers={(DOMAIN, stove_id)}, name=title,
        manufacturer="Brahma", model="BTouchPellet",
        configuration_url=LIVRET_LINK,
    )
