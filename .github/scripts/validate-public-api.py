"""Validate established public SDK exports."""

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

print(f"SDK version: {version('python-pironman')}")
