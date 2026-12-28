"""Regression tests for conservative hardware recognition."""

import pytest

from pironman import PironmanDeviceInfo
from pironman.models import detect_model, resolve_model


@pytest.mark.parametrize(
    ("metadata", "expected"),
    [
        ({"id": "pironman5-max"}, "max"),
        ({"id": "pironman5-mini"}, "mini"),
        ({"id": "pironman5"}, "base"),
        ({"id": "pironman5-pro-max"}, "pro_max"),
        (
            {"id": "pironman5-max", "name": "Pironman 5"},
            "max",
        ),
        (
            {"id": "pironman5-max", "model": "Pironman 5 Max"},
            "max",
        ),
        (
            {"id": "pironman5-max", "variant": "MAX"},
            "max",
        ),
        (
            {"id": "pironman5-max", "model": "Pironman 5 Mini"},
            None,
        ),
        (
            {"id": "pironman5-mini", "variant": "max"},
            None,
        ),
        (
            {"id": "pironman5-max", "name": "Pironman 5 Mini"},
            None,
        ),
        (
            {"id": "future-device", "name": "Pironman 5 Max"},
            None,
        ),
        (
            {"id": "pironman5-max", "variant": "future"},
            None,
        ),
        (
            {"id": "pironman5-ultra", "name": "Pironman 5"},
            "ultra",
        ),
        (
            {"id": "pironman5-ultra", "name": "Pironman 5 Max"},
            None,
        ),
        (
            {"id": "pironman5-max", "model": None},
            "max",
        ),
        (
            {"id": "pironman5-max", "model": " "},
            "max",
        ),
        (
            {"id": "pironman5-max", "model": []},
            None,
        ),
        (
            {"id": 123, "name": "Pironman 5 Max"},
            None,
        ),
        ({"name": "Pironman 5 Max"}, "max"),
        ({"name": "Pironman 5"}, None),
        ({}, None),
    ],
)
def test_consistent_metadata(metadata, expected):
    """Recognize only consistent model evidence."""
    assert detect_model(metadata) == expected
    assert PironmanDeviceInfo.from_api(metadata).model == expected


def test_manual_selection_contract_is_preserved():
    """Preserve the existing explicit selection API."""
    assert resolve_model(
        {"id": "pironman5-mini", "variant": "max"},
        "max",
    ) == ("max", "manual")


def test_conflicting_automatic_selection():
    """Expose conflicts as unknown automatic detection."""
    assert resolve_model(
        {"id": "pironman5-mini", "variant": "max"},
    ) == (None, "unknown")
