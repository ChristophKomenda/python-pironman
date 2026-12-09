"""Reject unsafe profile resolution from conflicting metadata."""

import pytest

from conformance.hardware_profiles import (
    MAX_1_3_21,
    resolve_hardware_profile,
)
from pironman import PironmanDeviceInfo


@pytest.mark.parametrize(
    "identity",
    [
        {"id": "pironman5-max", "model": "Pironman 5 Mini"},
        {"id": "pironman5-mini", "variant": "max"},
        {"id": "future-device", "name": "Pironman 5 Max"},
        {"id": "pironman5-ultra", "name": "Pironman 5 Max"},
        {"id": "pironman5-max", "model": []},
    ],
)
def test_untrusted_model_metadata_rejected(identity):
    """Never resolve a write profile from ambiguous hardware."""
    metadata = PironmanDeviceInfo.from_api(
        {
            **identity,
            "version": "1.3.21",
            "peripherals": ["oled", "ws2812"],
        }
    )

    with pytest.raises(PermissionError):
        resolve_hardware_profile(metadata)

    with pytest.raises(PermissionError):
        MAX_1_3_21.get_binding("set-oled-enable", metadata)


def test_consistent_max_metadata_preserved():
    """Keep the existing verified schema profile available."""
    metadata = PironmanDeviceInfo.from_api(
        {
            "id": "pironman5-max",
            "name": "Pironman 5",
            "model": "Pironman 5 Max",
            "version": "1.3.21",
            "peripherals": ["oled"],
        }
    )

    profile = resolve_hardware_profile(metadata)

    assert profile is MAX_1_3_21
    assert (
        profile.get_binding("set-oled-enable", metadata).endpoint == "set-oled-enable"
    )
