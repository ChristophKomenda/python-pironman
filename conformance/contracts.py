"""Read-only API payload contract validation."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Violation:
    """Describe a contract violation without exposing values."""

    field: str
    reason: str


def is_number(value: object) -> bool:
    """Accept finite numbers without accepting booleans."""
    if isinstance(value, bool):
        return False

    if isinstance(value, int):
        return True

    return isinstance(value, float) and isfinite(value)


def validate_payload(
    endpoint: str,
    payload: object,
    *,
    strict: bool = False,
) -> list[Violation]:
    """Validate documented payload structure.

    Unknown fields are accepted for forward compatibility.
    Strict measurement requirements describe the Max profile.
    """
    supported = {
        "get-device-info",
        "get-data",
        "get-config",
        "get-ips",
        "get-api-info",
    }

    if endpoint not in supported:
        raise ValueError("Unsupported read endpoint")

    if not isinstance(payload, dict):
        return [Violation("$", "expected object")]

    issues: list[Violation] = []

    if endpoint == "get-device-info":
        for name in ("name", "version", "model"):
            value = payload.get(name)

            if value is not None and not isinstance(value, str):
                issues.append(Violation(name, "expected string"))

        peripherals = payload.get("peripherals")

        if peripherals is not None and (
            not isinstance(peripherals, list)
            or not all(
                isinstance(value, str) and value.strip() for value in peripherals
            )
        ):
            issues.append(Violation("peripherals", "expected string list"))

        if strict and not payload:
            issues.append(Violation("$", "empty device metadata"))

    if endpoint == "get-api-info":
        for name in (
            "api_version",
            "dashboard_version",
            "device_software_version",
            "device_id",
            "schema_version",
        ):
            value = payload.get(name)

            if value is not None and not isinstance(value, str):
                issues.append(Violation(name, "expected string"))

    if endpoint == "get-data":
        for name in (
            "cpu_temperature",
            "cpu_percent",
            "memory_percent",
        ):
            value = payload.get(name)

            if value is not None and not is_number(value):
                issues.append(Violation(name, "expected finite number"))

        if not payload:
            issues.append(Violation("$", "empty measurement object"))

    if endpoint == "get-ips":
        value = payload.get("mac_eth0")

        if value is not None and not isinstance(value, str):
            issues.append(Violation("mac_eth0", "expected string"))

    return issues
