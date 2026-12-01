"""Tests du décodeur avec des trames réelles (29/11/2026)."""

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "decoder", Path(__file__).parents[1] / "custom_components/magic_stove/decoder.py")
decoder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(decoder)

BLOB = ("0203031201280A08080B0C0D0E00282DC83CA091A5B4BEC8D2484B50555D01D00700000F50C83C"
        "040A0408050505030501013F326490A3C2000000003232324E30AD4B0501010902010201")
REALTIME = "000000000000;05:22;6;1;15;17;09;0;1;00;6;" + "0" * 42 + ";" + BLOB + ";"
CONFIG = "F8F005FEE037;10:25;6;2;16;0;1;" + "0" * 42 + ";" + BLOB + ";"


def test_decode_realtime():
    d = decoder.decode(REALTIME)
    assert d["state"] == "Refroidissement"
    assert d["setpoint"] == 21
    assert d["ambient"] == 23
    assert d["power"] == 1
    assert d["running"] is True
    assert d["error_active"] is False
    assert d["command_pending"] is None


def test_command_pending():
    assert decoder.decode(REALTIME, CONFIG, "f8f005fee037")["command_pending"] is True
    idle = "0" * 12 + CONFIG[12:]
    assert decoder.decode(REALTIME, idle, "f8f005fee037")["command_pending"] is False
