"""Transport FTP vers le cloud Brahma (lecture télémétrie + commandes)."""

import datetime
import ftplib
import io
import json
import re

HOST = "ftp16.cloud.brahma.it"
PORT = 21
BASE = "WebServer/BTouchPellet/0001/%s"
MAX_SIZE = 4096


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


def send_fields(credentials, stove_id, changes):
    """Réécrit config.txt en changeant les champs {index: valeur}.

    Le champ 0 reçoit la MAC du poêle (marqueur « commande en attente »),
    les champs 1-2 l'heure et le jour. Le poêle applique en ~1 min.
    """
    settings = _settings(credentials, stove_id)
    c = _client(settings)
    try:
        path = "%s/config.txt" % (BASE % stove_id)
        cur = _retr(c, path)
        fields = cur.split(";")
        if len(fields) < 9:
            raise ValueError("config.txt structure inattendue")
        now = datetime.datetime.now()
        fields[0] = stove_id.upper()
        fields[1] = "%02X:%02X" % (now.hour, now.minute)
        fields[2] = str(now.weekday())
        for idx, val in changes.items():
            if len(val) != len(fields[idx]):
                raise ValueError("longueur du champ %d modifiee" % idx)
            fields[idx] = val
        new = ";".join(fields)
        if len(new) != len(cur):
            raise ValueError("longueur config.txt modifiee")
        c.storbinary("STOR %s" % path, io.BytesIO(new.encode("latin1")))
    except ftplib.all_errors as exc:
        raise ValueError("FTP command failed: %s" % exc) from exc
    finally:
        c.close()


def send_setpoint(credentials, stove_id, temp):
    temp = max(5, min(35, int(round(float(temp)))))
    send_fields(credentials, stove_id, {4: "%02X" % temp})
    return temp
