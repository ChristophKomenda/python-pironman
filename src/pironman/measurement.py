"""Optional numeric validation for Pironman telemetry."""

import math
from collections.abc import Mapping
from copy import deepcopy


def numeric_measurement(value: object) -> int | float | None:
    """Return finite numeric values without accepting booleans."""
    if isinstance(value, bool):
        return None

    if isinstance(value, int):
        return value

    if isinstance(value, float) and math.isfinite(value):
        return value

    return None


class PironmanMeasurements:
    """Independent snapshot of optional Pironman telemetry."""

    __slots__ = ("_data",)

    def __init__(self, data: Mapping[str, object]) -> None:
        """Copy the raw payload without normalizing vendor fields."""
        self._data = deepcopy(dict(data))

    def numeric(self, key: str) -> int | float | None:
        """Return a finite numeric value without accepting booleans."""
        return numeric_measurement(self._data.get(key))

    def boolean(self, key: str) -> bool | None:
        """Return a boolean without coercing numeric values."""
        value = self._data.get(key)
        return value if isinstance(value, bool) else None

    def text(self, key: str) -> str | None:
        """Return a string without coercing other values."""
        value = self._data.get(key)
        return value if isinstance(value, str) else None

    def contains(self, key: str) -> bool:
        """Distinguish present fields from missing fields."""
        return key in self._data

    def raw(self) -> dict[str, object]:
        """Return an independent copy of the original payload."""
        return deepcopy(self._data)
