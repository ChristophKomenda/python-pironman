"""Regression tests for the shared measurement contract."""

import math
from decimal import Decimal

import pytest

from pironman import numeric_measurement


@pytest.mark.parametrize(
    "value",
    [
        0,
        1,
        -1,
        45.5,
        100.0,
        0.0,
        -0.0,
        -42.5,
        2**64,
        10**400,
        -(10**400),
        1.7976931348623157e308,
        5e-324,
    ],
)
def test_valid_measurement(value):
    """Preserve valid readings and original numeric types."""
    result = numeric_measurement(value)

    assert result == value
    assert type(result) is type(value)


@pytest.mark.parametrize(
    "value",
    [
        None,
        True,
        False,
        math.nan,
        math.inf,
        -math.inf,
        "45.5",
        "",
        "invalid",
        [],
        {},
        [42],
        {"value": 42},
        b"42",
        complex(42, 0),
        Decimal("42.5"),
        object(),
    ],
)
def test_invalid_measurement(value):
    """Reject malformed or unsupported measurements."""
    assert numeric_measurement(value) is None


def test_negative_zero():
    """Preserve the sign of floating-point zero."""
    result = numeric_measurement(-0.0)

    assert result == 0.0
    assert math.copysign(1.0, result) == -1.0


def test_raw_payload_preserved():
    """Keep validation optional and non-mutating."""
    payload = {
        "cpu_temperature": 45.5,
        "cpu_percent": False,
        "memory_percent": None,
        "fan_running": True,
        "storage": {"/dev/nvme0n1": {"usage": 0}},
    }

    assert numeric_measurement(payload["cpu_temperature"]) == 45.5
    assert numeric_measurement(payload["cpu_percent"]) is None
    assert numeric_measurement(payload["memory_percent"]) is None

    assert payload["cpu_percent"] is False
    assert payload["fan_running"] is True
    assert payload["storage"] == {"/dev/nvme0n1": {"usage": 0}}
