"""Chargement de l'intégration avec un poêle simulé en défaut 04 (aucun FTP)."""

from unittest.mock import patch

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant.helpers import issue_registry as ir  # noqa: E402
from pytest_homeassistant_custom_component.common import MockConfigEntry  # noqa: E402

BLOB = "0" * 80
RT_FAULT = "000000000000;14:28;5;1;15;14;0A;0;0;04;6;" + "0" * 42 + ";" + BLOB + ";"
RT_OK = RT_FAULT.replace(";0A;0;0;04;", ";05;0;1;00;")
CONFIG = "000000000000;10:25;5;1;15;0;1;" + "0" * 42 + ";" + BLOB + ";"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


async def _setup(hass, realtime):
    entry = MockConfigEntry(domain="magic_stove", title="Bestove Bravo", unique_id="aabbccddeeff",
                            data={"name": "Bestove Bravo", "stove_id": "aabbccddeeff", "interval": 60})
    entry.add_to_hass(hass)
    import custom_components.magic_stove  # noqa: F401  (charge le module à patcher)
    with patch("custom_components.magic_stove.fetch", return_value=(realtime, CONFIG)):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def test_fault_is_explained(hass, hass_client):
    entry = await _setup(hass, RT_FAULT)

    text = hass.states.get("sensor.bestove_bravo_defaut_explication")
    assert text.state == "ERR 04 · Perte de flamme (fumées trop froides)"
    attrs = hass.states.get("sensor.bestove_bravo_defaut").attributes
    assert attrs["code_livret"] == "ERR 04"
    assert attrs["fiche"] == "/magic_stove_livret/index.html#err-04"
    assert "granulés" in attrs["solutions"][0]

    issue = ir.async_get(hass).async_get_issue("magic_stove", "defaut_aabbccddeeff")
    assert issue is not None
    assert issue.translation_placeholders["code"] == "ERR 04"

    assert "poele-livret" in hass.data["frontend_panels"]
    client = await hass_client()
    for path in ("/magic_stove_livret/index.html", "/magic_stove_livret/livret_fr.json"):
        resp = await client.get(path)
        assert resp.status == 200, path

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue("magic_stove", "defaut_aabbccddeeff") is None
    assert "poele-livret" not in hass.data["frontend_panels"]


async def test_device_card_links_to_livret(hass):
    from homeassistant.helpers import device_registry as dr

    await _setup(hass, RT_OK)
    device = dr.async_get(hass).async_get_device(identifiers={("magic_stove", "aabbccddeeff")})
    assert device is not None
    assert device.configuration_url == "homeassistant://poele-livret"


async def test_livret_link_matches_panel_path(hass):
    from custom_components.magic_stove import const, livret

    assert const.LIVRET_LINK == "homeassistant://" + livret.PANEL_PATH


async def test_no_fault_no_issue(hass):
    await _setup(hass, RT_OK)
    assert hass.states.get("sensor.bestove_bravo_defaut_explication").state == "Aucun défaut"
    state_attrs = hass.states.get("sensor.bestove_bravo_etat").attributes
    assert state_attrs["icone_livret"] == "FLAME ON"
    assert ir.async_get(hass).async_get_issue("magic_stove", "defaut_aabbccddeeff") is None
