"""Validate established public SDK exports."""

import sys
from importlib.metadata import version

import pironman

expected = (
    "PironmanClient",
    "PironmanDeviceInfo",
    "PironmanAPIError",
    "normalize_mac",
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
