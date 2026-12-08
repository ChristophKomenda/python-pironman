"""Regression tests for configuration side-effect detection."""

from conformance.configuration_guard import (
    ConfigurationGuard,
    changed_paths,
    strictly_equal,
)
from conformance.write_adapter import EndpointBinding

BINDING = EndpointBinding(
    endpoint="set-rgb-brightness",
    config_path=("system", "rgb_brightness"),
    peripheral="ws2812",
)


def config(
    brightness: int = 25,
    fan: int = 3,
) -> dict[str, object]:

    return {
        "system": {
            "rgb_brightness": brightness,
            "gpio_fan_mode": fan,
            "oled_enable": True,
            "oled_pages": ["mix"],
        }
    }


def test_intended_change() -> None:

    guard = ConfigurationGuard(config())

    result = guard.verify(
        config(brightness=50),
        BINDING,
        50,
    )

    assert result.passed
    assert not result.unexpected_paths


def test_unexpected_fan_change() -> None:

    guard = ConfigurationGuard(config())

    result = guard.verify(
        config(brightness=50, fan=1),
        BINDING,
        50,
    )

    assert not result.passed
    assert result.target_verified

    assert result.unexpected_paths == (("system", "gpio_fan_mode"),)


def test_wrong_target() -> None:

    guard = ConfigurationGuard(config())

    result = guard.verify(
        config(),
        BINDING,
        50,
    )

    assert not result.passed
    assert not result.target_verified


def test_restoration() -> None:

    guard = ConfigurationGuard(config())

    assert guard.restoration_verified(config())

    assert not guard.restoration_verified(config(brightness=50))

    assert not guard.restoration_verified(config(fan=1))


def test_added_and_removed_fields() -> None:

    assert changed_paths(
        {"original": 1},
        {"added": 1},
    ) == {
        ("original",),
        ("added",),
    }


def test_nested_type_safety() -> None:

    assert not strictly_equal(True, 1)

    assert not strictly_equal(
        {"enabled": True},
        {"enabled": 1},
    )

    assert not strictly_equal(
        [True],
        [1],
    )

    assert strictly_equal(
        {"pages": ["mix"]},
        {"pages": ["mix"]},
    )


def test_snapshot_is_independent() -> None:

    original = {
        "system": {
            "rgb_brightness": 25,
        }
    }

    guard = ConfigurationGuard(original)

    original["system"]["rgb_brightness"] = 50

    assert not guard.restoration_verified(original)
