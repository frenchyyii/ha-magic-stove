"""Tests des données du livret (erreurs, icônes, branchements)."""

import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
DATA = json.loads((ROOT / "custom_components/magic_stove/livret/livret_fr.json").read_text(encoding="utf-8"))

spec = importlib.util.spec_from_file_location("build_docs", ROOT / "tools/build_docs.py")
build_docs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_docs)

EXPECTED_CODES = {"01", "02", "03", "04", "05", "50", "60", "06", "07", "08", "09",
                  "10", "11", "91", "92", "93", "94", "95", "96", "97", "98"}


def test_every_error_has_description_and_solutions():
    for err in DATA["erreurs"]:
        assert err["titre"].strip(), err["id"]
        assert len(err["description"].strip()) > 10, err["id"]
        assert err["solutions"], err["id"]
        assert all(s.strip() for s in err["solutions"]), err["id"]


def test_all_codes_of_the_booklet_are_present_once():
    codes = [c for err in DATA["erreurs"] for c in err["codes"]]
    assert len(codes) == len(set(codes))
    assert set(codes) == EXPECTED_CODES
    assert all(re.fullmatch(r"\d\d", c) for c in codes)


def test_ids_are_unique_anchors():
    ids = [e["id"] for e in DATA["erreurs"]]
    assert len(ids) == len(set(ids))
    assert all(re.fullmatch(r"err-\d\d", i) for i in ids)


def test_err04_matches_booklet():
    err = next(e for e in DATA["erreurs"] if "04" in e["codes"])
    assert "granulés" in err["solutions"][0]
    assert any("assistance" in s for s in err["solutions"])


def test_icons_and_boards():
    assert len(DATA["icones"]) == 17
    assert all(i["description"] for i in DATA["icones"])
    boards = {c["id"]: c for c in DATA["cartes"]}
    assert len(boards["carte-standard"]["broches"]) == 13
    assert len(boards["carte-wifi"]["broches"]) == 19
    for c in DATA["cartes"]:
        assert all(b["composant"] for b in c["broches"])


def test_no_phone_number_published():
    text = json.dumps(DATA, ensure_ascii=False)
    assert not re.search(r"0\d([ .]?\d\d){4}", text)
    doc = (ROOT / "docs/LIVRET.md").read_text(encoding="utf-8")
    assert not re.search(r"0\d([ .]?\d\d){4}", doc)


def test_docs_are_up_to_date():
    doc = (ROOT / "docs/LIVRET.md").read_text(encoding="utf-8")
    assert doc == build_docs.render(DATA), "lancer python3 tools/build_docs.py"


# --- Module livret.py (utilisé par les capteurs et l'alerte de réparation) ---

spec_l = importlib.util.spec_from_file_location(
    "livret", ROOT / "custom_components/magic_stove/livret.py")
livret = importlib.util.module_from_spec(spec_l)
spec_l.loader.exec_module(livret)


def test_error_info_err04():
    info = livret.error_info("04")
    assert info["code_livret"] == "ERR 04"
    assert info["titre"].startswith("Perte de flamme")
    assert info["solutions"][0].startswith("Vérifier s'il y a des granulés")
    assert info["fiche"] == "/magic_stove_livret/index.html#err-04"
    assert info["lien"].endswith("docs/LIVRET.md#err-04")


def test_error_info_shared_and_short_codes():
    assert livret.error_info("50")["fiche"].endswith("#err-05")
    assert livret.error_info("4")["code_livret"] == "ERR 04"
    assert livret.error_info(" 98 ")["code_livret"] == "ERR 98"


def test_error_info_none_and_unknown():
    assert livret.error_info("00")["code_livret"] is None
    assert livret.error_info(None)["code_livret"] is None
    unknown = livret.error_info("2C")
    assert unknown["code_livret"] == "ERR 2C"
    assert unknown["titre"] == "Code inconnu du livret"
    assert unknown["solutions"]


def test_error_summary_is_short():
    assert livret.error_summary("00") == "Aucun défaut"
    assert livret.error_summary("04") == "ERR 04 · Perte de flamme (fumées trop froides)"
    for err in DATA["erreurs"]:
        assert len(livret.error_summary(err["codes"][0])) < 255


def test_state_icons_match_decoder_states():
    spec_d = importlib.util.spec_from_file_location(
        "decoder", ROOT / "custom_components/magic_stove/decoder.py")
    decoder = importlib.util.module_from_spec(spec_d)
    spec_d.loader.exec_module(decoder)
    for icon in DATA["icones"]:
        if icon["etat"]:
            assert icon["etat"] in decoder.STATES
    assert livret.state_icon("Combustion")["nom"] == "FLAME ON"
    assert livret.state_icon("Arret") is None


def test_panel_files_exist():
    page = (ROOT / "custom_components/magic_stove/livret/index.html").read_text(encoding="utf-8")
    assert "livret_fr.json" in page
    assert livret.PAGE_URL == livret.STATIC_URL + "/index.html"


def test_panel_has_back_button():
    page = (ROOT / "custom_components/magic_stove/livret/index.html").read_text(encoding="utf-8")
    assert 'id="retour"' in page and "Retour au poêle" in page
    assert '.get("retour")' in page
    # Seuls les chemins internes à Home Assistant sont acceptés
    assert 'q.charAt(0) === "/" && q.charAt(1) !== "/"' in page
    assert "callService" not in page


def test_acknowledgement_value_is_documented_only():
    vals = {v["valeur"]: v for v in DATA["journal"]["valeurs"]}
    assert vals["37"]["signification"] == "Déverrouillage / acquittement de l'erreur"
    assert vals["2E"]["statut"] == "déduit" and vals["37"]["statut"] == "déduit"
    assert vals["01"]["statut"] == "confirmé" and vals["2A"]["statut"] == "confirmé"
    assert "aucune commande" in vals["37"]["note"]
    # Aucune commande d'acquittement dans le code de l'intégration
    pkg = ROOT / "custom_components/magic_stove"
    for f in pkg.glob("*.py"):
        assert "37" not in f.read_text(encoding="utf-8").replace("2037", ""), f.name
