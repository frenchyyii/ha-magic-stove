"""Données du livret d'instructions (lecture seule, sans dépendance à Home Assistant).

Source : livret/livret_fr.json. Le code défaut lu dans realtime.txt (champ 9)
est rapproché des codes affichés par l'écran (« ERR 04 ») par sa valeur brute
à deux caractères : « 04 » -> ERR 04.
"""

import json
from functools import lru_cache
from pathlib import Path

LIVRET_DIR = Path(__file__).parent / "livret"
LIVRET_FILE = LIVRET_DIR / "livret_fr.json"
# Page de documentation servie par Home Assistant (voir __init__.py)
STATIC_URL = "/magic_stove_livret"
PAGE_URL = STATIC_URL + "/index.html"
PANEL_PATH = "poele-livret"
DOC_URL = "https://github.com/frenchyyii/ha-magic-stove/blob/main/docs/LIVRET.md"


@lru_cache(maxsize=1)
def load():
    return json.loads(LIVRET_FILE.read_text(encoding="utf-8"))


def _norm(raw):
    raw = str(raw).strip().upper()
    if raw.isdigit() and len(raw) == 1:
        raw = "0" + raw
    return raw


def find_error(raw):
    """Fiche du livret pour un code défaut brut (« 04 »), ou None."""
    code = _norm(raw)
    for err in load()["erreurs"]:
        if code in err["codes"]:
            return err
    return None


def error_info(raw):
    """Attributs à afficher pour un code défaut (aucun défaut si 00)."""
    code = _norm(raw) if raw is not None else None
    if code in (None, "", "00", "0"):
        return {"code_livret": None, "titre": "Aucun défaut", "description": None,
                "solutions": [], "fiche": PAGE_URL + "#erreurs", "lien": DOC_URL}
    err = find_error(code)
    if err is None:
        return {"code_livret": "ERR %s" % code,
                "titre": "Code inconnu du livret",
                "description": "Le code %s ne figure pas dans le tableau des erreurs du livret." % code,
                "solutions": ["Lire le code affiché sur l'écran du poêle.",
                              "Contacter un centre d'assistance."],
                "fiche": PAGE_URL + "#erreurs", "lien": DOC_URL}
    return {"code_livret": "ERR %s" % code, "titre": err["titre"],
            "description": err["description"], "solutions": list(err["solutions"]),
            "fiche": "%s#%s" % (PAGE_URL, err["id"]),
            "lien": "%s#%s" % (DOC_URL, err["id"])}


def error_summary(raw):
    """Texte court (< 255 caractères) pour l'état d'un capteur."""
    info = error_info(raw)
    if info["code_livret"] is None:
        return info["titre"]
    return ("%s · %s" % (info["code_livret"], info["titre"]))[:255]


def state_icon(state_name):
    """Icône du livret correspondant à un état du poêle (nom du décodeur)."""
    for icon in load()["icones"]:
        if icon.get("etat") == state_name:
            return icon
    return None
