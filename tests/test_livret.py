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
