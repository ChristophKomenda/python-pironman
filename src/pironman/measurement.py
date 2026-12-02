"""Optional numeric validation for Pironman telemetry."""

import math


def numeric_measurement(value: object) -> int | float | None:
    """Return finite numeric values without accepting booleans."""
    if isinstance(value, bool):
        return None

    if isinstance(value, int):
        return value

    if isinstance(value, float) and math.isfinite(value):
        return value

    return None
