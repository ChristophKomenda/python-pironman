"""Pironman enclosure model identification (independent of Home Assistant)."""

from __future__ import annotations

from collections.abc import Mapping

MODEL_NAMES = {
    "base": "Pironman 5",
    "mini": "Pironman 5 Mini",
    "max": "Pironman 5 Max",
    "pro_max": "Pironman 5 Pro Max",
    "ultra": "Pironman 5 Ultra",
}

MODEL_IDS = {
    "pironman5": "base",
    "pironman5-mini": "mini",
    "pironman5-max": "max",
    "pironman5-pro-max": "pro_max",
    "pironman5-ultra": "ultra",
    "ups": "ultra",
}

AUTO = "auto"


def normalize_model(value: object) -> str | None:
    """Normalize vendor model variants without guessing from peripherals."""
    if not isinstance(value, str):
        return None
    key = value.strip().casefold().replace("_", "-")
    if key in MODEL_IDS:
        return MODEL_IDS[key]
    if key in ("base", "mini", "max", "pro-max", "ultra"):
        return "pro_max" if key == "pro-max" else key
    names = {name.casefold(): key for key, name in MODEL_NAMES.items()}
    return names.get(key)


def detect_model(info: Mapping[str, object] | None) -> str | None:
    """Detect models from consistent explicit API metadata.

    Conflicting model identifiers and unknown non-empty explicit
    identifiers are rejected rather than silently selecting a model.

    Generic device names are not sufficient model evidence.
    """
    if not isinstance(info, Mapping):
        return None

    candidates: set[str] = set()

    for key in ("id", "variant", "model_id", "product_id", "product", "model"):
        value = info.get(key)
        if value is None:
            continue

        if isinstance(value, str) and not value.strip():
            continue

        result = normalize_model(value)

        if result is None:
            return None

        candidates.add(result)

    name = normalize_model(info.get("name"))

    if name is not None and name != "base":
        candidates.add(name)

    if len(candidates) != 1:
        return None

    return next(iter(candidates))


def resolve_model(
    info: Mapping[str, object] | None, selection: str = AUTO
) -> tuple[str | None, str]:
    """Return (model, detection source). A manual selection always wins."""
    if selection != AUTO:
        model = normalize_model(selection)
        if model is None:
            raise ValueError(f"Unsupported model: {selection}")
        return model, "manual"
    detected = detect_model(info)
    return detected, "automatic" if detected else "unknown"
