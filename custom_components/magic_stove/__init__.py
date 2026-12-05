"""Magic Stove - intégration Home Assistant pour poêles Brahma BTouchPellet (Bestove)."""

import asyncio
from datetime import timedelta
from pathlib import Path
import logging

from homeassistant.const import Platform
from homeassistant.core import callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from . import livret
from .const import CREDENTIALS_FILE, DOMAIN
from .decoder import decode
from .transport import fetch

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.NUMBER, Platform.SELECT,
             Platform.BUTTON]


async def async_setup_entry(hass, entry):
    stove_id = entry.data["stove_id"]
    interval = int(entry.data["interval"])
    credentials = Path(hass.config.path(CREDENTIALS_FILE))

    def read():
        realtime, config = fetch(credentials, stove_id)
        return decode(realtime, config, stove_id)

    async def update():
        for attempt in range(3):
            try:
                return await hass.async_add_executor_job(read)
            except Exception as exc:
                detail = str(exc) if type(exc) is ValueError and str(exc).startswith(("Invalid telemetry field:", "Trame realtime", "Negative state", "FTP telemetry unavailable:", "Oversized file")) else type(exc).__name__
                if attempt == 2:
                    raise UpdateFailed("Telemetry error: %s" % detail) from exc
                await asyncio.sleep(2)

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
    # Livret lu hors de la boucle d'événements (les capteurs l'utilisent).
    await hass.async_add_executor_job(livret.load)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Livret : page de documentation dans la barre latérale + alerte dans
    # Paramètres > Réparations quand le poêle signale un défaut.
    await _async_setup_livret_panel(hass)

    @callback
    def _error_issue():
        _update_error_issue(hass, entry, stove_id, coordinator.data)

    entry.async_on_unload(coordinator.async_add_listener(_error_issue))
    _error_issue()
    return True


def _issue_id(stove_id):
    return "defaut_%s" % stove_id


@callback
def _update_error_issue(hass, entry, stove_id, data):
    """Crée, met à jour ou supprime l'alerte « défaut » (lecture seule)."""
    if not data or not data.get("error_active"):
        ir.async_delete_issue(hass, DOMAIN, _issue_id(stove_id))
        return
    info = livret.error_info(data.get("error_raw"))
    ir.async_create_issue(
        hass, DOMAIN, _issue_id(stove_id),
        is_fixable=False, is_persistent=False,
        severity=ir.IssueSeverity.ERROR,
        learn_more_url=info["lien"],
        translation_key="stove_error",
        translation_placeholders={
            "stove": entry.title,
            "code": info["code_livret"],
            "titre": info["titre"],
            "description": info["description"] or "",
            "solutions": "\n".join("- %s" % s for s in info["solutions"]),
            "fiche": info["fiche"],
        },
    )


async def _async_setup_livret_panel(hass):
    """Sert livret/ et ajoute l'onglet « Poêle – livret » (une seule fois)."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    if not domain_data.get("_livret_static"):
        path = str(livret.LIVRET_DIR)
        if hasattr(hass.http, "async_register_static_paths"):
            from homeassistant.components.http import StaticPathConfig
            await hass.http.async_register_static_paths(
                [StaticPathConfig(livret.STATIC_URL, path, False)])
        else:  # Home Assistant < 2024.7
            hass.http.register_static_path(livret.STATIC_URL, path, False)
        domain_data["_livret_static"] = True
    if not domain_data.get("_livret_panel"):
        from homeassistant.components import frontend
        frontend.async_register_built_in_panel(
            hass, "iframe", sidebar_title="Poêle – livret",
            sidebar_icon="mdi:book-open-variant",
            frontend_url_path=livret.PANEL_PATH,
            config={"url": livret.PAGE_URL}, require_admin=False,
        )
        domain_data["_livret_panel"] = True


async def async_unload_entry(hass, entry):
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        domain_data = hass.data.get(DOMAIN, {})
        domain_data.pop(entry.entry_id, None)
        ir.async_delete_issue(hass, DOMAIN, _issue_id(entry.data["stove_id"]))
        if domain_data.get("_livret_panel") and not any(
                not k.startswith("_") for k in domain_data):
            from homeassistant.components import frontend
            frontend.async_remove_panel(hass, livret.PANEL_PATH)
            domain_data["_livret_panel"] = False
    return ok
