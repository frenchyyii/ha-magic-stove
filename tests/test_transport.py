"""Tests de l'envoi de commande (FTP simulé, aucune connexion réelle)."""

import ftplib
import importlib.util
import json
import sys
import types
from pathlib import Path

import pytest

PKG = Path(__file__).parents[1] / "custom_components/magic_stove"
pkg = types.ModuleType("ms_pkg")
pkg.__path__ = [str(PKG)]
sys.modules["ms_pkg"] = pkg
for name in ("decoder", "transport"):
    spec = importlib.util.spec_from_file_location("ms_pkg." + name, PKG / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["ms_pkg." + name] = mod
    spec.loader.exec_module(mod)
transport = sys.modules["ms_pkg.transport"]

from test_decoder import (  # noqa: E402
    IDLE_CONFIG, MAC, OFF_CONFIG, REALTIME, REALTIME_MAX, REALTIME_OFF,
)


class FakeFTP:
    def __init__(self, files, fail_stor=0):
        self.files, self.fail_stor, self.stored = files, fail_stor, []

    def retrbinary(self, cmd, cb):
        cb(self.files[cmd.split("/")[-1]].encode("latin1"))

    def storbinary(self, cmd, buf):
        if self.fail_stor:
            self.fail_stor -= 1
            raise ftplib.error_perm("550 file busy")
        self.stored.append(buf.read().decode("latin1"))

    def close(self):
        pass


@pytest.fixture
def creds(tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({MAC: {"username": "u", "password": "p"}}))
    return p


def run(monkeypatch, creds, fake, **kw):
    monkeypatch.setattr(transport, "_client", lambda s: fake)
    monkeypatch.setattr(transport.time, "sleep", lambda d: None)
    return transport.send_command(creds, MAC, **kw)


def test_send_power_writes_config(monkeypatch, creds):
    fake = FakeFTP({"realtime.txt": REALTIME, "config.txt": IDLE_CONFIG})
    run(monkeypatch, creds, fake, power=2)
    assert len(fake.stored) == 1
    assert fake.stored[0].split(";")[3:6] == ["2", "15", "0"]


def test_retry_on_transient_550(monkeypatch, creds):
    fake = FakeFTP({"realtime.txt": REALTIME, "config.txt": IDLE_CONFIG}, fail_stor=2)
    run(monkeypatch, creds, fake, mode="Auto")
    assert fake.stored[0].split(";")[5] == "1"


def test_gives_up_after_attempts(monkeypatch, creds):
    fake = FakeFTP({"realtime.txt": REALTIME, "config.txt": IDLE_CONFIG}, fail_stor=5)
    with pytest.raises(ValueError):
        run(monkeypatch, creds, fake, power=2)
    assert fake.stored == []


def test_no_write_when_already_at_max(monkeypatch, creds):
    fake = FakeFTP({"realtime.txt": REALTIME_MAX, "config.txt": IDLE_CONFIG})
    assert run(monkeypatch, creds, fake, power=5) is None
    assert fake.stored == []


def test_no_write_when_already_at_min(monkeypatch, creds):
    fake = FakeFTP({"realtime.txt": REALTIME, "config.txt": IDLE_CONFIG})
    assert run(monkeypatch, creds, fake, power=1) is None
    assert fake.stored == []


@pytest.mark.parametrize("power", [0, 6])
def test_out_of_range_rejected_before_connecting(monkeypatch, creds, power):
    def no_client(settings):
        raise AssertionError("aucune connexion attendue")
    monkeypatch.setattr(transport, "_client", no_client)
    with pytest.raises(ValueError):
        transport.send_command(creds, MAC, power=power)


def test_power_5_from_4_writes(monkeypatch, creds):
    rt4 = REALTIME_MAX.replace(";5;16;", ";4;16;", 1)
    fake = FakeFTP({"realtime.txt": rt4, "config.txt": IDLE_CONFIG})
    run(monkeypatch, creds, fake, power=5)
    assert fake.stored[0].split(";")[3] == "5"


def test_send_power_from_select_option(monkeypatch, creds):
    # le menu déroulant passe l'option texte, convertie en entier
    fake = FakeFTP({"realtime.txt": REALTIME, "config.txt": IDLE_CONFIG})
    monkeypatch.setattr(transport, "_client", lambda s: fake)
    transport.send_power(creds, MAC, int("3"))
    assert fake.stored[0].split(";")[3] == "3"


def test_select_option_5_at_5_writes_nothing(monkeypatch, creds):
    fake = FakeFTP({"realtime.txt": REALTIME_MAX, "config.txt": IDLE_CONFIG})
    monkeypatch.setattr(transport, "_client", lambda s: fake)
    transport.send_power(creds, MAC, int("5"))
    assert fake.stored == []


def test_send_on_writes_field_6(monkeypatch, creds):
    fake = FakeFTP({"realtime.txt": REALTIME_OFF, "config.txt": OFF_CONFIG})
    monkeypatch.setattr(transport, "_client", lambda s: fake)
    transport.send_on_off(creds, MAC, True)
    assert len(fake.stored) == 1
    assert fake.stored[0].split(";")[3:7] == ["1", "15", "0", "1"]


def test_send_off_writes_field_6(monkeypatch, creds):
    fake = FakeFTP({"realtime.txt": REALTIME, "config.txt": IDLE_CONFIG})
    monkeypatch.setattr(transport, "_client", lambda s: fake)
    transport.send_on_off(creds, MAC, False)
    assert fake.stored[0].split(";")[6] == "0"


def test_no_write_when_already_on(monkeypatch, creds):
    fake = FakeFTP({"realtime.txt": REALTIME, "config.txt": IDLE_CONFIG})
    monkeypatch.setattr(transport, "_client", lambda s: fake)
    assert transport.send_on_off(creds, MAC, True) is None
    assert fake.stored == []
