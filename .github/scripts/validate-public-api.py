"""Validate established public SDK exports."""

import sys
from importlib.metadata import version

import pironman

expected = (
    "PironmanClient",
    "PironmanDeviceInfo",
    "PironmanAPIInfo",
    "PironmanMeasurements",
    "PironmanAPIError",
    "normalize_mac",
    "numeric_measurement",
    "power_measurements",
)

for name in expected:
    obj = getattr(pironman, name)
    assert callable(obj), name
    print(f"PASS: {name}")

assert not any(
    name == "conformance" or name.startswith("conformance.") for name in sys.modules
), "Importing the SDK must not load synchronous conformance tooling"

print("PASS: SDK import isolated from conformance tooling")

print(f"SDK version: {version('python-pironman')}")


assert pironman.numeric_measurement(45.5) == 45.5
assert pironman.numeric_measurement(10**400) == 10**400
assert pironman.numeric_measurement(False) is None
assert pironman.numeric_measurement(float("nan")) is None

print("PASS: Public numeric measurement contract")
