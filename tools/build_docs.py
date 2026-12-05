"""Génère docs/LIVRET.md à partir de custom_components/magic_stove/livret/livret_fr.json.

Usage : python3 tools/build_docs.py
Le test tests/test_livret.py vérifie que docs/LIVRET.md est à jour.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "custom_components/magic_stove/livret/livret_fr.json"
OUT = ROOT / "docs/LIVRET.md"


def label(err):
    return " / ".join("ERR %s" % c for c in err["codes"])


def render(data):
    src = data["source"]
    out = [
        "# Livret du poêle : erreurs, icônes et branchements",
        "",
        "> Généré par `tools/build_docs.py` depuis "
        "[`livret_fr.json`](../custom_components/magic_stove/livret/livret_fr.json). "
        "Ne pas modifier à la main.",
        "",
        "Source : %s, édition du %s, pages %s." % (src["titre"], src["edition"], src["pages"]),
        "",
        src["note"],
        "",
        "## Sommaire des erreurs",
        "",
        "| Code | Erreur |",
        "|---|---|",
    ]
    for e in data["erreurs"]:
        out.append("| [%s](#%s) | %s |" % (label(e), e["id"], e["titre"]))
    out += ["", "## Erreurs", ""]
    out += ["- %s" % n for n in data["notes_erreurs"]]
    j = data["journal"]
    out += ["", "**%s**" % j["titre"], "", j["note"], "",
            "| Code | Signification | Statut | Remarque |", "|---|---|---|---|"]
    out += ["| `%s` | %s | %s | %s |" % (v["valeur"], v["signification"], v["statut"], v["note"])
            for v in j["valeurs"]]
    for e in data["erreurs"]:
        out += ["", '<a id="%s"></a>' % e["id"], "",
                "### %s · %s" % (label(e), e["titre"]), "", e["description"], ""]
        if e.get("texte_incertain"):
            out += ["> ℹ️ %s" % e["texte_incertain"], ""]
        out.append("**Solutions**")
        out.append("")
        out += ["%d. %s" % (i, s) for i, s in enumerate(e["solutions"], 1)]
    out += ["", "## Icônes de l'écran", "", "| Icône | Symbole | Signification | État dans Home Assistant |",
            "|---|---|---|---|"]
    for i in data["icones"]:
        desc = i["description"] + (" — " + i["note"] if i.get("note") else "")
        out.append("| %s | %s | %s | %s |" % (i["nom"] or "—", i["symbole"] or "—", desc, i["etat"] or "—"))
    ent = data["entretien"]
    out += ["", "## %s" % ent["titre"], "", ent["texte"], ""]
    out += ["- %s" % p for p in ent["points"]]
    out.append("")
    out += ["> ⚠️ %s" % a for a in ent["avertissements"]]
    for carte in data["cartes"]:
        out += ["", "## %s" % carte["titre"], ""]
        if carte.get("modele"):
            out += ["Modèle : %s." % carte["modele"], ""]
        out += ["> ℹ️ %s" % carte["note"], ""]
        if carte["id"] == "carte-wifi":
            out += ["| Connecteur | Type | Broches | Connexion / composant | Libellé du livret |",
                    "|---|---|---|---|---|"]
            for b in carte["broches"]:
                out.append("| %s | %s | %s | %s | %s |" % (
                    b["connecteur"], b["type"], b["broches"] or "—", b["composant"], b["libelle_livret"]))
        else:
            out += ["| Connecteur | Type | Sigle | Connexion / composant |", "|---|---|---|---|"]
            for b in carte["broches"]:
                out.append("| %s | %s | %s | %s |" % (
                    b["connecteur"] or "—", b["type"] or "—", b["sigle"], b["composant"]))
    return "\n".join(out) + "\n"


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    OUT.write_text(render(data), encoding="utf-8")


if __name__ == "__main__":
    main()
