"""Endpoint-specific configuration contract tests."""

import pytest

from conformance.write_contracts import validate_write_value
from conformance.write_policy import WRITE_RULES

VALID: dict[str, object] = {
    "set-fan-mode": 3,
    "set-fan-led": "follow",
    "set-rgb-enable": True,
    "set-rgb-color": "#123abc",
    "set-rgb-brightness": 50,
    "set-rgb-style": "solid",
    "set-rgb-speed": 100,
    "set-oled-enable": False,
    "set-oled-rotation": 180,
    "set-oled-pages": ["mix", "ips"],
    "set-oled-sleep-timeout": 60,
}


def test_complete_endpoint_coverage() -> None:
    assert set(VALID) == set(WRITE_RULES)


@pytest.mark.parametrize(
    ("endpoint", "value"),
    list(VALID.items()),
)
def test_valid_values(
    endpoint: str,
    value: object,
) -> None:
    validate_write_value(endpoint, value)


@pytest.mark.parametrize(
    ("endpoint", "value"),
    [
        ("shutdown", True),
        ("set-fan-mode", True),
        ("set-fan-mode", 5),
        ("set-fan-led", "invalid"),
        ("set-rgb-enable", 1),
        ("set-rgb-color", "123abc"),
        ("set-rgb-color", "#123abz"),
        ("set-rgb-brightness", -1),
        ("set-rgb-brightness", 101),
        ("set-rgb-speed", False),
        ("set-rgb-style", []),
        ("set-oled-enable", "true"),
        ("set-oled-rotation", 90),
        ("set-oled-pages", []),
        ("set-oled-pages", ["invalid"]),
        ("set-oled-pages", [1]),
        ("set-oled-sleep-timeout", -1),
    ],
)
def test_invalid_values(
    endpoint: str,
    value: object,
) -> None:
    with pytest.raises(ValueError):
        validate_write_value(endpoint, value)
