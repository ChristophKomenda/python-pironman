"""Tests for Pironman identity and capability metadata."""

import pytest

from pironman import PironmanDeviceInfo
from pironman.models import (
    detect_model,
    normalize_model,
    resolve_model,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("pironman5", "base"),
        ("pironman5-mini", "mini"),
        ("pironman5-max", "max"),
        ("pironman5-pro-max", "pro_max"),
        ("pironman5-ultra", "ultra"),
        ("Pironman 5 Ultra", "ultra"),
        ("ups", "ultra"),
        ("Pironman 5 Max", "max"),
        ("Pironman 5 Mini", "mini"),
        ("Pironman 5 Pro Max", "pro_max"),
        ("Pironman 5", "base"),
        ("pro_max", "pro_max"),
        ("base", "base"),
        ("mini", "mini"),
        ("max", "max"),
        ("unknown", None),
        (None, None),
        (123, None),
    ],
)
def test_normalize_model(value, expected):
    """Recognize known model identifiers."""
    assert normalize_model(value) == expected


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({"id": "pironman5"}, "base"),
        ({"id": "pironman5-max"}, "max"),
        ({"variant": "mini"}, "mini"),
        ({"model_id": "pironman5-pro-max"}, "pro_max"),
        ({"name": "Pironman 5 Max"}, "max"),
        ({"name": "Pironman 5"}, None),
        ({"peripherals": ["oled", "rgb"]}, None),
        ({}, None),
        (None, None),
    ],
)
def test_detect_model(data, expected):
    """Detect models without guessing from peripherals."""
    assert detect_model(data) == expected


def test_manual_model_selection():
    """Allow explicit model selection."""
    assert resolve_model(
        {"id": "pironman5"},
        "max",
    ) == ("max", "manual")


def test_automatic_model_selection():
    """Resolve automatically detected models."""
    assert resolve_model(
        {"id": "pironman5-max"},
    ) == ("max", "automatic")


def test_unknown_model_selection():
    """Preserve unknown hardware."""
    assert resolve_model({}) == (None, "unknown")


def test_invalid_manual_selection():
    """Reject unsupported model selections."""
    with pytest.raises(ValueError):
        resolve_model({}, "invalid")


def test_device_metadata():
    """Parse complete device metadata."""
    info = PironmanDeviceInfo.from_api(
        {
            "id": "pironman5-max",
            "name": "Pironman 5 Max",
            "version": "1.3.21",
            "device_uid": "synthetic-device-a",
            "peripherals": ["oled", "rgb", "storage"],
        }
    )

    assert info.model == "max"
    assert info.model_id == "pironman5-max"
    assert info.version == "1.3.21"
    assert info.device_uid == "synthetic-device-a"
    assert info.has_persistent_identity
    assert info.supports("oled") is True
    assert info.supports("OLED") is True
    assert info.supports("unknown") is False


def test_legacy_device_without_uid():
    """Support current firmware without a persistent UID."""
    info = PironmanDeviceInfo.from_api(
        {
            "id": "pironman5-max",
            "version": "1.3.21",
        }
    )

    assert info.model == "max"
    assert info.device_uid is None
    assert not info.has_persistent_identity
    assert info.supports("oled") is None


def test_model_id_is_not_device_uid():
    """Never use a model identifier as a hardware identifier."""
    info = PironmanDeviceInfo.from_api({"id": "pironman5-max"})

    assert info.model_id == "pironman5-max"
    assert info.device_uid is None


def test_two_devices_same_model():
    """Distinguish future devices sharing the same model."""
    first = PironmanDeviceInfo.from_api(
        {
            "id": "pironman5-max",
            "device_uid": "synthetic-device-a",
        }
    )

    second = PironmanDeviceInfo.from_api(
        {
            "id": "pironman5-max",
            "device_uid": "synthetic-device-b",
        }
    )

    assert first.model == second.model
    assert first.device_uid != second.device_uid


@pytest.mark.parametrize(
    "value",
    [None, "", " ", 123, True, [], {}],
)
def test_invalid_uid(value):
    """Reject malformed or empty device identifiers."""
    info = PironmanDeviceInfo.from_api({"device_uid": value})

    assert info.device_uid is None


@pytest.mark.parametrize(
    "value",
    [None, "oled", {}, [123], ["oled", None], [""]],
)
def test_unknown_capabilities(value):
    """Do not infer capabilities from malformed metadata."""
    info = PironmanDeviceInfo.from_api({"peripherals": value})

    assert info.peripherals is None
    assert info.supports("oled") is None


def test_empty_capabilities():
    """Distinguish empty metadata from unavailable metadata."""
    info = PironmanDeviceInfo.from_api({"peripherals": []})

    assert info.peripherals == frozenset()
    assert info.supports("oled") is False


def test_duplicate_capabilities():
    """Normalize duplicate peripheral names."""
    info = PironmanDeviceInfo.from_api({"peripherals": ["OLED", "oled", " oled "]})

    assert info.peripherals == frozenset({"oled"})


def test_empty_metadata():
    """Handle an empty device metadata response."""
    info = PironmanDeviceInfo.from_api({})

    assert info.name is None
    assert info.model is None
    assert info.model_id is None
    assert info.version is None
    assert info.device_uid is None
    assert info.peripherals is None
