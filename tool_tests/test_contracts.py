"""Test API payload contracts without hardware."""

import pytest

from conformance.contracts import (
    Violation,
    is_number,
    validate_payload,
)


@pytest.mark.parametrize(
    "value",
    [0, -1, 45.5, 10**400],
)
def test_valid_numbers(value: object) -> None:
    assert is_number(value)


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        None,
        "42",
        [],
        {},
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_invalid_numbers(value: object) -> None:
    assert not is_number(value)


def test_device_metadata() -> None:
    assert not validate_payload(
        "get-device-info",
        {
            "name": "Pironman",
            "version": "1.3.21",
            "model": "max",
            "peripherals": ["oled"],
            "future_field": True,
        },
        strict=True,
    )


def test_invalid_device_metadata() -> None:
    issues = validate_payload(
        "get-device-info",
        {
            "name": 1,
            "version": False,
            "model": [],
            "peripherals": ["oled", None],
        },
    )

    assert {issue.field for issue in issues} == {
        "name",
        "version",
        "model",
        "peripherals",
    }


def test_invalid_peripheral_container() -> None:
    assert validate_payload(
        "get-device-info",
        {"peripherals": "oled"},
    )


def test_empty_metadata() -> None:
    assert not validate_payload("get-device-info", {})
    assert validate_payload("get-device-info", {}, strict=True)


def test_measurements() -> None:
    assert not validate_payload(
        "get-data",
        {
            "cpu_temperature": 42.5,
            "cpu_percent": 0,
            "memory_percent": 30,
            "future_sensor": [1, 2],
        },
    )


@pytest.mark.parametrize(
    "value",
    ["42", True, float("inf")],
)
def test_invalid_measurement(value: object) -> None:
    assert validate_payload(
        "get-data",
        {"cpu_temperature": value},
    ) == [
        Violation(
            "cpu_temperature",
            "expected finite number",
        )
    ]


def test_empty_measurement() -> None:
    assert validate_payload("get-data", {})


def test_configuration() -> None:
    assert not validate_payload("get-config", {})


def test_network() -> None:
    assert not validate_payload("get-ips", {})
    assert not validate_payload("get-ips", {"mac_eth0": "00:11:22:33:44:55"})
    assert validate_payload("get-ips", {"mac_eth0": 123})


def test_api_info_metadata() -> None:
    assert not validate_payload(
        "get-api-info",
        {
            "api_version": "1.0",
            "dashboard_version": None,
            "device_software_version": "1.4.4",
            "device_id": "pironman5-ultra",
            "schema_version": "1.0",
            "future_field": True,
        },
        strict=True,
    )
    assert not validate_payload("get-api-info", {})
    assert validate_payload("get-api-info", {"schema_version": 1}) == [
        Violation("schema_version", "expected string"),
    ]


def test_non_object() -> None:
    assert validate_payload("get-data", []) == [Violation("$", "expected object")]


def test_unknown_endpoint() -> None:
    with pytest.raises(ValueError):
        validate_payload("shutdown", {})
