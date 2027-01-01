"""Regression tests for observed hardware profile mappings."""

from dataclasses import replace

import pytest

from conformance.hardware_profiles import (
    MAX_1_3_21,
    MAX_BINDINGS,
    resolve_hardware_profile,
)
from conformance.inventory import ENDPOINTS, PREVIEW_WRITE_ENDPOINTS
from conformance.write_adapter import extract_setting
from pironman.device import PironmanDeviceInfo

METADATA = PironmanDeviceInfo(
    name="Pironman",
    model="max",
    model_id="pironman5-max",
    version="1.3.21",
    device_uid=None,
    peripherals=frozenset(
        {
            "gpio_fan_mode",
            "gpio_fan_led",
            "ws2812",
            "oled",
            "oled_sleep",
        }
    ),
)

# Synthetic values using physically observed field names
# and types. These are not physical configuration dumps.

CONFIG = {
    "system": {
        "gpio_fan_mode": 3,
        "gpio_fan_led": "follow",
        "rgb_enable": True,
        "rgb_color": "#123456",
        "rgb_brightness": 50,
        "rgb_style": "solid",
        "rgb_speed": 25,
        "oled_enable": True,
        "oled_rotation": 0,
        "oled_pages": ["mix", "ips"],
        "oled_sleep_timeout": 60,
    }
}

EXPECTED = {
    "set-fan-mode": ("gpio_fan_mode", "gpio_fan_mode"),
    "set-fan-led": ("gpio_fan_led", "gpio_fan_led"),
    "set-rgb-enable": ("rgb_enable", "ws2812"),
    "set-rgb-color": ("rgb_color", "ws2812"),
    "set-rgb-brightness": ("rgb_brightness", "ws2812"),
    "set-rgb-style": ("rgb_style", "ws2812"),
    "set-rgb-speed": ("rgb_speed", "ws2812"),
    "set-oled-enable": ("oled_enable", "oled"),
    "set-oled-rotation": ("oled_rotation", "oled"),
    "set-oled-pages": ("oled_pages", "oled"),
    "set-oled-sleep-timeout": (
        "oled_sleep_timeout",
        "oled_sleep",
    ),
}


def test_complete_write_inventory() -> None:
    expected = {endpoint.path for endpoint in ENDPOINTS if endpoint.method == "POST"}

    assert PREVIEW_WRITE_ENDPOINTS.isdisjoint(MAX_BINDINGS)
    assert set(MAX_BINDINGS) | PREVIEW_WRITE_ENDPOINTS == expected
    assert len(MAX_BINDINGS) == 11


def test_resolve_verified_profile() -> None:
    assert resolve_hardware_profile(METADATA) is MAX_1_3_21


@pytest.mark.parametrize("endpoint", list(EXPECTED))
def test_all_configuration_bindings(endpoint: str) -> None:
    field, peripheral = EXPECTED[endpoint]

    profile = resolve_hardware_profile(METADATA)

    binding = profile.get_binding(
        endpoint,
        METADATA,
    )

    assert binding.config_path == ("system", field)
    assert binding.peripheral == peripheral

    assert extract_setting(CONFIG, binding) == CONFIG["system"][field]


@pytest.mark.parametrize(
    ("model", "version"),
    [
        (None, "1.3.21"),
        ("max", None),
        ("max", "1.3.22"),
        ("mini", "1.3.21"),
        ("ultra", "1.3.21"),
    ],
)
def test_unknown_profiles_denied(
    model: str | None,
    version: str | None,
) -> None:
    metadata = replace(
        METADATA,
        model=model,
        version=version,
    )

    with pytest.raises(PermissionError):
        resolve_hardware_profile(metadata)


@pytest.mark.parametrize(
    "capabilities",
    [
        None,
        frozenset(),
        frozenset({"oled"}),
    ],
)
def test_missing_rgb_capability(
    capabilities: frozenset[str] | None,
) -> None:
    metadata = replace(
        METADATA,
        peripherals=capabilities,
    )

    with pytest.raises(PermissionError):
        MAX_1_3_21.get_binding(
            "set-rgb-brightness",
            metadata,
        )


def test_direct_profile_model_mismatch() -> None:
    metadata = replace(METADATA, model="mini")

    with pytest.raises(PermissionError):
        MAX_1_3_21.get_binding(
            "set-rgb-brightness",
            metadata,
        )


def test_direct_profile_version_mismatch() -> None:
    metadata = replace(METADATA, version="1.3.22")

    with pytest.raises(PermissionError):
        MAX_1_3_21.get_binding(
            "set-rgb-brightness",
            metadata,
        )


@pytest.mark.parametrize("endpoint", ["shutdown", *sorted(PREVIEW_WRITE_ENDPOINTS)])
def test_unsupported_endpoint_denied(endpoint: str) -> None:
    with pytest.raises(ValueError):
        MAX_1_3_21.get_binding(
            endpoint,
            METADATA,
        )


def test_legacy_model_detection() -> None:
    metadata = PironmanDeviceInfo.from_api(
        {
            "id": "pironman5-max",
            "model": None,
            "version": "1.3.21",
            "peripherals": ["ws2812"],
        }
    )

    assert metadata.model == "max"

    assert resolve_hardware_profile(metadata) is MAX_1_3_21
