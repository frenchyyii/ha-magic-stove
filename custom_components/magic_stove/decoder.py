"""Décodage des fichiers realtime.txt / config.txt du BTouchPellet."""

STATES = [
    "Arret", "Pret", "Preventilation", "Allumage", "Prechauffage",
    "Combustion", "Mode economique", "Surchauffe", "Nettoyage",
    "Refroidissement", "Verrouillage", "Maintenance manuelle",
]


def decode(raw, config_raw=None, stove_id=None):
    f = raw.strip().split(";")
    if len(f) < 11:
        raise ValueError("Trame realtime inattendue")
    state = int(f[6], 16)
    error = int(f[9], 16)
    data = {
        "state_code": state,
        "state": STATES[state] if state < len(STATES) else "Inconnu (%d)" % state,
        "power": int(f[3]),
        "setpoint": int(f[4], 16),
        "ambient": int(f[5], 16),
        "error_code": error,
        "running": state not in (0, 1),
        "error_active": error != 0,
        "command_pending": None,
    }
    if config_raw and stove_id:
        # config.txt champ 0 = adresse MAC du poêle tant qu'une commande
        # envoyée n'a pas encore été prise en compte par le poêle.
        c = config_raw.strip().split(";")
        data["command_pending"] = c[0].strip().lower() == stove_id.lower()
    return data
