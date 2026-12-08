"""Explicit safety policies for optional write conformance."""

from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import Final


class WriteProfile(StrEnum):
    """Supported hardware validation profiles."""

    READ_ONLY = "read-only"
    WRITE_SAFE = "write-safe"
    WRITE_FULL = "write-full"


class WriteRisk(StrEnum):
    """Classify hardware write operations."""

    REVERSIBLE = "reversible"
    SAME_VALUE_ONLY = "same-value-only"


@dataclass(frozen=True)
class WriteRule:
    """Describe the safety requirements of a write endpoint."""

    endpoint: str
    risk: WriteRisk
    requires_snapshot: bool = True
    requires_readback: bool = True
    requires_restore_verification: bool = True


WRITE_RULES: Final = MappingProxyType(
    {
        endpoint: WriteRule(endpoint, WriteRisk.REVERSIBLE)
        for endpoint in (
            "set-fan-led",
            "set-rgb-enable",
            "set-rgb-color",
            "set-rgb-brightness",
            "set-rgb-style",
            "set-rgb-speed",
            "set-oled-enable",
            "set-oled-rotation",
            "set-oled-pages",
            "set-oled-sleep-timeout",
        )
    }
    | {
        "set-fan-mode": WriteRule(
            "set-fan-mode",
            WriteRisk.SAME_VALUE_ONLY,
        )
    }
)


@dataclass(frozen=True)
class WriteAuthorization:
    """Explicit permission for a planned hardware write."""

    profile: WriteProfile = WriteProfile.READ_ONLY
    allow_writes: bool = False
    dry_run: bool = True


def authorize_write(
    endpoint: str,
    authorization: WriteAuthorization,
    *,
    capability_confirmed: bool = False,
    snapshot_verified: bool = False,
    same_value: bool = False,
) -> WriteRule:
    """Validate a proposed operation without performing network I/O."""

    rule = WRITE_RULES.get(endpoint)

    if rule is None:
        raise ValueError("Unsupported write endpoint")

    if authorization.profile is WriteProfile.READ_ONLY:
        raise PermissionError("Read-only profile")

    if authorization.profile not in (
        WriteProfile.WRITE_SAFE,
        WriteProfile.WRITE_FULL,
    ):
        raise PermissionError("Unknown write profile")

    if authorization.allow_writes is not True:
        raise PermissionError("Explicit write authorization required")

    if authorization.dry_run is not False:
        raise PermissionError("Dry-run mode")

    if capability_confirmed is not True:
        raise PermissionError("Hardware capability not confirmed")

    if snapshot_verified is not True:
        raise PermissionError("Verified recovery snapshot required")

    if rule.risk is WriteRisk.SAME_VALUE_ONLY:
        if authorization.profile is not WriteProfile.WRITE_FULL:
            raise PermissionError("Extended profile required")

        if same_value is not True:
            raise PermissionError("Fan mode changes are prohibited")

    return rule
