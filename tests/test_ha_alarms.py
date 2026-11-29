"""Tests for the HA custom component's alarm descriptions (no HA needed)."""
import importlib.util
from pathlib import Path

_PATH = Path(__file__).parent.parent / "ha/custom_components/ecoforest/alarms.py"
_spec = importlib.util.spec_from_file_location("ecoforest_alarms", _PATH)
alarms = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(alarms)


def test_describe_known_code():
    assert alarms.describe("A008") == "Maximum water pressure"
    assert "Fit a bigger expansion vessel." in alarms.solutions("A008")


def test_describe_tolerates_whitespace_and_case():
    assert alarms.describe(" a008 ") == "Maximum water pressure"


def test_describe_no_alarm():
    for value in (None, "N", "", " N "):
        assert alarms.describe(value) == alarms.NO_ALARM
        assert alarms.solutions(value) == []
        assert not alarms.is_alarm(value)


def test_describe_unknown_code():
    assert alarms.describe("A077") == "Unknown alarm (A077)"
    assert alarms.solutions("A077") == []


def test_every_entry_is_complete():
    for code, (description, fixes) in alarms.ALARMS.items():
        assert code.startswith("A") and len(code) == 4
        assert description and len(description) < 255
        assert fixes and all(isinstance(f, str) and f for f in fixes)


def test_solutions_returns_a_copy():
    alarms.solutions("A007").append("x")
    assert "x" not in alarms.solutions("A007")
