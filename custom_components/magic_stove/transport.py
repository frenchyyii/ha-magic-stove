"""Transport FTP vers le cloud Brahma (lecture télémétrie + commandes)."""

import datetime
import ftplib
import io
import json
import logging
import re
import time

from .decoder import POWER_MAX, POWER_MIN, build_config, is_noop

HOST = "ftp16.cloud.brahma.it"
PORT = 21
BASE = "WebServer/BTouchPellet/0001/%s"
MAX_SIZE = 4096
_LOGGER = logging.getLogger(__name__)


def _client(settings):
    use_tls = settings.get("tls", True)
    if use_tls:
        import ssl
        ctx = ssl.create_default_context()
        ctx.set_ciphers("DEFAULT:@SECLEVEL=1")
        c = ftplib.FTP_TLS(context=ctx, timeout=10)
    else:
        c = ftplib.FTP(timeout=10)
    c.connect(HOST, PORT)
    c.login(settings["username"], settings["password"])
    if use_tls:
        c.prot_p()
    return c


def _settings(credentials, stove_id):
    if not re.fullmatch(r"[0-9a-f]{12}", stove_id):
        raise ValueError("Invalid stove ID")
    return json.loads(credentials.read_text())[stove_id]


def _retr(c, path):
    data = bytearray()
    c.retrbinary("RETR %s" % path, data.extend)
    if len(data) > MAX_SIZE:
        raise ValueError("Oversized file")
    return data.decode("latin1")


def fetch(credentials, stove_id):
    """Retourne (realtime.txt, config.txt) en texte."""
    settings = _settings(credentials, stove_id)
    c = _client(settings)
    path = BASE % stove_id
    try:
        realtime = _retr(c, "%s/realtime.txt" % path)
        try:
            config = _retr(c, "%s/config.txt" % path)
        except ftplib.all_errors:
            config = None
        return realtime, config
    except ftplib.all_errors as exc:
        raise ValueError("FTP telemetry unavailable: %s" % type(exc).__name__) from exc
    finally:
        c.close()


def _is_transient(exc):
    """550 passager pendant que le poêle réécrit config.txt, ou erreur 4xx."""
    if isinstance(exc, ftplib.error_temp):
        return True
    return isinstance(exc, ftplib.error_perm) and str(exc).startswith("550")


def send_command(credentials, stove_id, power=None, setpoint=None, mode=None,
                 on=None, attempts=3, delay=3):
    """Réécrit config.txt pour changer débit, consigne, mode et/ou marche.

    Rien n'est écrit si le poêle est déjà à la valeur demandée, et un débit
    hors de 1-5 est refusé avant toute connexion. Les autres valeurs sont
    recopiées depuis realtime.txt. Le champ 0 reçoit la MAC du poêle.
    Une erreur FTP 550 passagère est réessayée.
    """
    if power is not None and not POWER_MIN <= int(power) <= POWER_MAX:
        raise ValueError("debit hors plage %d-%d" % (POWER_MIN, POWER_MAX))
    settings = _settings(credentials, stove_id)
    path = BASE % stove_id
    for attempt in range(attempts):
        c = _client(settings)
        try:
            realtime = _retr(c, "%s/realtime.txt" % path)
            if is_noop(realtime, power=power, setpoint=setpoint, mode=mode,
                       on=on):
                return None  # déjà à la valeur demandée : rien à écrire
            cur = _retr(c, "%s/config.txt" % path)
            new = build_config(cur, realtime, stove_id, datetime.datetime.now(),
                               power=power, setpoint=setpoint, mode=mode,
                               on=on)
            c.storbinary("STOR %s/config.txt" % path,
                         io.BytesIO(new.encode("latin1")))
            _LOGGER.info("Commande envoyée : config.txt champs 3-6 = %s",
                         ";".join(new.split(";")[3:7]))
            return new
        except ftplib.all_errors as exc:
            if attempt + 1 < attempts and _is_transient(exc):
                time.sleep(delay)
                continue
            raise ValueError("FTP command failed: %s" % type(exc).__name__) from exc
        finally:
            c.close()


def send_setpoint(credentials, stove_id, temp):
    send_command(credentials, stove_id, setpoint=temp)


def send_power(credentials, stove_id, power):
    send_command(credentials, stove_id, power=int(power))


def send_mode(credentials, stove_id, mode):
    send_command(credentials, stove_id, mode=mode)


def send_on_off(credentials, stove_id, on):
    """Allume (on=True) ou éteint (on=False) : config.txt champ 6 à 1 / 0.

    Rien n'est écrit si realtime.txt champ 8 vaut déjà la valeur demandée.
    Confirmation attendue dans log.txt : 01 (allumage) ou 2A (extinction).
    """
    return send_command(credentials, stove_id, on=bool(on))
