"""Typed device identity and capability metadata."""

from collections.abc import Mapping
from dataclasses import dataclass

from .models import detect_model


def _optional_string(value: object) -> str | None:
    """Return a non-empty string when available."""
    if not isinstance(value, str):
        return None

    value = value.strip()
    return value or None


def _parse_peripherals(value: object) -> frozenset[str] | None:
    """Parse explicit peripheral metadata without guessing."""
    if not isinstance(value, list):
        return None

    if not all(isinstance(item, str) and item.strip() for item in value):
        return None

    return frozenset(item.strip().casefold() for item in value)


@dataclass(frozen=True, slots=True)
class PironmanDeviceInfo:
    """Identity and capabilities reported by a Pironman device."""

    name: str | None
    model: str | None
    model_id: str | None
    version: str | None
    device_uid: str | None
    peripherals: frozenset[str] | None

    @classmethod
    def from_api(
        cls,
        data: Mapping[str, object],
    ) -> "PironmanDeviceInfo":
        """Parse vendor device metadata."""
        return cls(
            name=_optional_string(data.get("name")),
            model=detect_model(data),
            model_id=_optional_string(data.get("id")),
            version=_optional_string(data.get("version")),
            device_uid=_optional_string(data.get("device_uid")),
            peripherals=_parse_peripherals(data.get("peripherals")),
        )

    @property
    def has_persistent_identity(self) -> bool:
        """Return whether the API supplies a candidate device UID."""
        return self.device_uid is not None

    def supports(self, peripheral: str) -> bool | None:
        """Return explicit support or None when unknown."""
        if self.peripherals is None:
            return None

        return peripheral.strip().casefold() in self.peripherals


@dataclass(frozen=True, slots=True)
class PironmanAPIInfo:
    """Optional version metadata from the vendor get-api-info endpoint."""

    api_version: str | None
    dashboard_version: str | None
    device_software_version: str | None
    device_id: str | None
    schema_version: str | None

    @classmethod
    def from_api(cls, data: Mapping[str, object]) -> "PironmanAPIInfo":
        """Keep missing/invalid metadata unknown; ignore unrelated fields."""
        return cls(
            api_version=_optional_string(data.get("api_version")),
            dashboard_version=_optional_string(data.get("dashboard_version")),
            device_software_version=_optional_string(
                data.get("device_software_version")
            ),
            device_id=_optional_string(data.get("device_id")),
            schema_version=_optional_string(data.get("schema_version")),
        )
