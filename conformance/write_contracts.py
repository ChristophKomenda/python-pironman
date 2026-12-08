"""Validate endpoint-specific configuration values."""

import re
from typing import Final

from conformance.write_policy import WRITE_RULES

CHOICES: Final = {
    "set-fan-led": frozenset({"on", "off", "follow"}),
    "set-rgb-style": frozenset(
        {
            "solid",
            "breathing",
            "flow",
            "flow_reverse",
            "rainbow",
            "rainbow_reverse",
            "hue_cycle",
        }
    ),
}

BOOLEAN_ENDPOINTS: Final = frozenset({"set-rgb-enable", "set-oled-enable"})

PERCENT_ENDPOINTS: Final = frozenset({"set-rgb-brightness", "set-rgb-speed"})

OLED_PAGES: Final = frozenset({"mix", "performance", "ips", "disk"})


def validate_write_value(
    endpoint: str,
    value: object,
) -> None:
    """Reject unsupported endpoints and malformed settings."""
    if endpoint not in WRITE_RULES:
        raise ValueError("Unsupported write endpoint")

    valid = False

    if endpoint in BOOLEAN_ENDPOINTS:
        valid = type(value) is bool

    elif endpoint in PERCENT_ENDPOINTS:
        valid = type(value) is int and 0 <= value <= 100

    elif endpoint in CHOICES:
        valid = isinstance(value, str) and value in CHOICES[endpoint]

    elif endpoint == "set-fan-mode":
        valid = type(value) is int and value in range(5)

    elif endpoint == "set-rgb-color":
        valid = (
            isinstance(value, str)
            and re.fullmatch(r"#[0-9a-fA-F]{6}", value) is not None
        )

    elif endpoint == "set-oled-rotation":
        valid = type(value) is int and value in (0, 180)

    elif endpoint == "set-oled-sleep-timeout":
        valid = type(value) is int and value >= 0

    elif endpoint == "set-oled-pages":
        valid = (
            isinstance(value, list)
            and bool(value)
            and all(isinstance(page, str) and page in OLED_PAGES for page in value)
        )

    if not valid:
        raise ValueError(f"{endpoint}: invalid configuration value")
