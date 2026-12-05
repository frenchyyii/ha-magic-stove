"""Tests du décodeur / encodeur avec des trames réelles anonymisées."""

import datetime
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "decoder", Path(__file__).parents[1] / "custom_components/magic_stove/decoder.py")
decoder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(decoder)

MAC = "aabbccddeeff"  # identifiant fictif
BLOB = ("0203031201280A08080B0C0D0E00282DC83CA091A5B4BEC8D2484B50555D01D00700000F50C83C"
        "040A0408050505030501013F326490A3C2000000003232324E30AD4B0501010902010201")
# realtime : débit 1, consigne 0x15 (21 °C), ambiante 0x17, état 09, mode 0 (manuel)
REALTIME = "000000000000;05:22;6;1;15;17;09;0;1;00;6;" + "0" * 42 + ";" + BLOB + ";"
# realtime en combustion, débit 2, consigne 0x16 (22 °C), mode 1 (auto)
REALTIME_AUTO = "000000000000;17:2D;4;2;16;14;05;1;1;00;6;" + "0" * 42 + ";" + BLOB + ";"
# config.txt périmé : débit 2, consigne 0x16, mode 0, commande en attente
CONFIG = MAC.upper() + ";10:25;6;2;16;0;1;" + "0" * 42 + ";" + BLOB + ";"
IDLE_CONFIG = "0" * 12 + CONFIG[12:]
NOW = datetime.datetime(2026, 12, 4, 23, 45)  # vendredi -> jour 4


def fields(s):
    return s.split(";")


def test_decode_realtime():
    d = decoder.decode(REALTIME)
    assert d["state"] == "Refroidissement"
    assert d["setpoint"] == 21
    assert d["ambient"] == 23
    assert d["power"] == 1
    assert d["mode_code"] == 0
    assert d["mode"] == "Manuel"
    assert d["running"] is True
    assert d["error_active"] is False
    assert d["command_pending"] is None


def test_decode_auto_combustion():
    d = decoder.decode(REALTIME_AUTO)
    assert d["state"] == "Combustion"
    assert d["power"] == 2
    assert d["setpoint"] == 22
    assert d["mode"] == "Auto"


def test_command_pending():
    assert decoder.decode(REALTIME, CONFIG, MAC)["command_pending"] is True
    assert decoder.decode(REALTIME, IDLE_CONFIG, MAC)["command_pending"] is False


def test_build_power_copies_setpoint_and_mode_from_realtime():
    new = fields(decoder.build_config(IDLE_CONFIG, REALTIME, MAC, NOW, power=2))
    assert new[0] == MAC.upper()
    assert new[1] == "17:2D"
    assert new[2] == "4"
    assert new[3] == "2"
    assert new[4] == "15"  # consigne réelle (21 °C), pas la valeur périmée 0x16
    assert new[5] == "0"
    assert new[6:] == fields(IDLE_CONFIG)[6:]


def test_build_mode_auto_and_manual():
    auto = fields(decoder.build_config(IDLE_CONFIG, REALTIME, MAC, NOW, mode="Auto"))
    assert (auto[3], auto[4], auto[5]) == ("1", "15", "1")
    manual = fields(decoder.build_config(IDLE_CONFIG, REALTIME_AUTO, MAC, NOW, mode=0))
    assert (manual[3], manual[4], manual[5]) == ("2", "16", "0")


def test_build_setpoint_keeps_power_and_mode():
    new = fields(decoder.build_config(IDLE_CONFIG, REALTIME_AUTO, MAC, NOW, setpoint=23.4))
    assert (new[3], new[4], new[5]) == ("2", "17", "1")
    clamped = fields(decoder.build_config(IDLE_CONFIG, REALTIME, MAC, NOW, setpoint=50))
    assert clamped[4] == "23"  # 35 °C max


def test_build_keeps_length():
    new = decoder.build_config(IDLE_CONFIG, REALTIME, MAC, NOW, power=3)
    assert len(new) == len(IDLE_CONFIG)


# realtime au débit maximal 5
REALTIME_MAX = "000000000000;17:2D;4;5;16;14;05;0;1;00;6;" + "0" * 42 + ";" + BLOB + ";"


def test_build_power_bounds_1_to_5():
    for p in (1, 4, 5):
        assert fields(decoder.build_config(IDLE_CONFIG, REALTIME, MAC, NOW, power=p))[3] == str(p)


def test_power_options_are_1_to_5():
    assert decoder.POWER_OPTIONS == ["1", "2", "3", "4", "5"]
    for opt in decoder.POWER_OPTIONS:
        new = decoder.build_config(IDLE_CONFIG, REALTIME, MAC, NOW, power=int(opt))
        assert fields(new)[3] == opt


def test_is_noop():
    assert decoder.is_noop(REALTIME_MAX, power=5) is True
    assert decoder.is_noop(REALTIME_MAX, power=4) is False
    assert decoder.is_noop(REALTIME, power=1) is True
    assert decoder.is_noop(REALTIME, setpoint=21) is True
    assert decoder.is_noop(REALTIME, setpoint=22) is False
    assert decoder.is_noop(REALTIME, mode="Manuel") is True
    assert decoder.is_noop(REALTIME, mode="Auto") is False


@pytest.mark.parametrize("kwargs", [{"power": 0}, {"power": 6}, {"mode": 2},
                                    {"mode": "Eco"}])
def test_build_rejects_out_of_range(kwargs):
    with pytest.raises(ValueError):
        decoder.build_config(IDLE_CONFIG, REALTIME, MAC, NOW, **kwargs)


def test_build_rejects_bad_config():
    with pytest.raises(ValueError):
        decoder.build_config("A;B;C", REALTIME, MAC, NOW, power=1)


# realtime à l'arrêt : état 00, drapeau marche/arrêt (champ 8) à 0
REALTIME_OFF = "000000000000;13:1A;5;1;15;17;00;0;0;00;6;" + "0" * 42 + ";" + BLOB + ";"
# config.txt laissé par une commande d'arrêt : champ 6 à 0
OFF_CONFIG = IDLE_CONFIG.replace(";16;0;1;", ";16;0;0;", 1)


def test_decode_on_flag():
    assert decoder.decode(REALTIME)["switched_on"] is True
    assert decoder.decode(REALTIME_OFF)["switched_on"] is False


def test_build_on_and_off_set_field_6_only():
    on = fields(decoder.build_config(OFF_CONFIG, REALTIME_OFF, MAC, NOW, on=True))
    assert (on[0], on[3], on[4], on[5], on[6]) == (MAC.upper(), "1", "15", "0", "1")
    off = fields(decoder.build_config(IDLE_CONFIG, REALTIME, MAC, NOW, on=False))
    assert (off[3], off[4], off[5], off[6]) == ("1", "15", "0", "0")
    assert off[7:] == fields(IDLE_CONFIG)[7:]


def test_other_commands_copy_on_flag_from_realtime():
    # un 0 resté dans config.txt ne doit pas éteindre le poêle en marche
    new = fields(decoder.build_config(OFF_CONFIG, REALTIME, MAC, NOW, power=2))
    assert new[6] == "1"
    # et une commande à l'arrêt ne doit pas le rallumer
    new = fields(decoder.build_config(IDLE_CONFIG, REALTIME_OFF, MAC, NOW, power=2))
    assert new[6] == "0"


def test_is_noop_on_off():
    assert decoder.is_noop(REALTIME, on=True) is True
    assert decoder.is_noop(REALTIME, on=False) is False
    assert decoder.is_noop(REALTIME_OFF, on=False) is True
    assert decoder.is_noop(REALTIME_OFF, on=True) is False


def test_log_confirmation_values():
    assert (decoder.LOG_IGNITION, decoder.LOG_SHUTDOWN) == ("01", "2A")


def test_params_block_copied_from_realtime():
    # config.txt avec un bloc de paramètres périmé : on renvoie celui du poêle
    stale = IDLE_CONFIG.replace("326490A3", "326030BF")
    assert stale != IDLE_CONFIG
    new = fields(decoder.build_config(stale, REALTIME, MAC, NOW, on=False))
    assert new[7:9] == fields(REALTIME)[11:13]
    assert len(";".join(new)) == len(stale)


def test_decode_keeps_raw_error_code():
    d = decoder.decode(REALTIME.replace(";1;00;6;", ";1;04;6;"))
    assert d["error_raw"] == "04"
    assert d["error_code"] == 4
    assert d["error_active"] is True
