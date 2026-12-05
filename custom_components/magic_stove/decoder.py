"""Décodage / encodage des fichiers realtime.txt / config.txt du BTouchPellet.

realtime.txt : [3] débit (décimal), [4] consigne (hex), [5] ambiante (hex),
[6] état (hex), [7] mode (1 auto / 0 manuel), [9] défaut (hex).
config.txt : [0] MAC = commande en attente, [1] heure (hex), [2] jour,
[3] débit (décimal 1-5), [4] consigne (hex), [5] mode (1 auto / 0 manuel).
"""

STATES = [
    "Arret", "Pret", "Preventilation", "Allumage", "Prechauffage",
    "Combustion", "Mode economique", "Surchauffe", "Nettoyage",
    "Refroidissement", "Verrouillage", "Maintenance manuelle",
]

MODES = {0: "Manuel", 1: "Auto"}
MODE_CODES = {v: k for k, v in MODES.items()}
POWER_MIN, POWER_MAX = 1, 5
POWER_OPTIONS = [str(p) for p in range(POWER_MIN, POWER_MAX + 1)]
SETPOINT_MIN, SETPOINT_MAX = 5, 35

# Index des champs de config.txt
CFG_POWER, CFG_SETPOINT, CFG_MODE = 3, 4, 5


def decode(raw, config_raw=None, stove_id=None):
    f = raw.strip().split(";")
    if len(f) < 11:
        raise ValueError("Trame realtime inattendue")
    def parse(index, base, name):
        try:
            return int(f[index], base)
        except ValueError as exc:
            raise ValueError("Invalid telemetry field: " + name) from exc

    state = parse(6, 16, "state")
    if state < 0:
        raise ValueError("Negative state code")
    error = parse(9, 16, "error_code")
    mode_code = parse(7, 10, "mode")
    data = {
        "state_code": state,
        "state": STATES[state] if state < len(STATES) else "Inconnu (%d)" % state,
        "power": parse(3, 10, "power"),
        "setpoint": parse(4, 16, "setpoint"),
        "ambient": parse(5, 16, "ambient"),
        "error_code": error,
        "mode_code": mode_code,
        "mode": MODES.get(mode_code, "Inconnu (%d)" % mode_code),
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


def build_config(cur_config, realtime, stove_id, now, power=None,
                 setpoint=None, mode=None):
    """Construit le nouveau config.txt pour une commande.

    Débit, consigne et mode sont toujours recopiés depuis realtime.txt (état
    réel du poêle) pour ne changer que la valeur demandée : config.txt peut
    contenir des valeurs périmées (l'application officielle et la télécommande
    n'écrivent pas dans ce fichier).
    """
    fields = cur_config.strip("\r\n").split(";")
    rt = realtime.strip().split(";")
    if len(fields) < 9 or len(rt) < 11:
        raise ValueError("config.txt structure inattendue")
    try:
        cur_power = int(rt[3])
        cur_setpoint = int(rt[4], 16)
        cur_mode = int(rt[7])
    except ValueError as exc:
        raise ValueError("realtime.txt illisible") from exc

    power = cur_power if power is None else int(power)
    setpoint = cur_setpoint if setpoint is None else int(round(float(setpoint)))
    if isinstance(mode, str):
        if mode not in MODE_CODES:
            raise ValueError("mode inconnu: %s" % mode)
        mode = MODE_CODES[mode]
    mode = cur_mode if mode is None else int(mode)

    if not POWER_MIN <= power <= POWER_MAX:
        raise ValueError("debit hors plage 1-5")
    if mode not in MODES:
        raise ValueError("mode hors plage 0-1")
    setpoint = max(SETPOINT_MIN, min(SETPOINT_MAX, setpoint))

    changes = {
        0: stove_id.upper(),
        1: "%02X:%02X" % (now.hour, now.minute),
        2: str(now.weekday()),
        CFG_POWER: str(power),
        CFG_SETPOINT: "%02X" % setpoint,
        CFG_MODE: str(mode),
    }
    for idx, val in changes.items():
        if len(val) != len(fields[idx]):
            raise ValueError("longueur du champ %d modifiee" % idx)
        fields[idx] = val
    new = ";".join(fields)
    if len(new) != len(cur_config.strip("\r\n")):
        raise ValueError("longueur config.txt modifiee")
    return new


def is_noop(realtime, power=None, setpoint=None, mode=None):
    """Vrai si la commande ne change rien à l'état réel du poêle.

    Évite par exemple de redemander le débit 5 quand le poêle y est déjà.
    """
    d = decode(realtime)
    if power is not None and int(power) != d["power"]:
        return False
    if setpoint is not None:
        sp = max(SETPOINT_MIN, min(SETPOINT_MAX, int(round(float(setpoint)))))
        if sp != d["setpoint"]:
            return False
    if mode is not None:
        code = MODE_CODES.get(mode, mode) if isinstance(mode, str) else int(mode)
        if code != d["mode_code"]:
            return False
    return True
