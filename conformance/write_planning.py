"""Read-only planning for optional hardware write conformance."""

from pathlib import Path
from typing import TypedDict

from conformance.device_lock import device_lock
from conformance.hardware_profiles import resolve_hardware_profile
from conformance.write_adapter import extract_setting
from conformance.write_policy import (
    WRITE_RULES,
    WriteProfile,
    WriteRisk,
)
from pironman import PironmanClient


class PlannedEndpoint(TypedDict):
    """Redacted endpoint planning result."""

    endpoint: str
    risk: str
    status: str
    reason: str


class PlanReport(TypedDict):
    """Versioned, machine-readable dry-run report."""

    schema_version: int
    operation: str
    profile: str
    model: str
    vendor_version: str
    outcome: str
    writes_performed: int
    recovery_pending: bool
    summary: dict[str, int]
    endpoints: list[PlannedEndpoint]


async def build_write_plan(
    *,
    client: PironmanClient,
    expected_identity: str,
    state_directory: Path,
    profile: WriteProfile,
) -> PlanReport:
    """Inspect device compatibility without performing writes."""

    if profile not in (
        WriteProfile.WRITE_SAFE,
        WriteProfile.WRITE_FULL,
    ):
        raise ValueError("Unsupported write planning profile")

    with device_lock(
        state_directory,
        expected_identity,
    ) as journal_path:
        if await client.async_get_device_identity() != expected_identity:
            raise PermissionError("Device identity mismatch")

        metadata = await client.async_get_device_metadata()

        hardware = resolve_hardware_profile(metadata)

        recovery_pending = journal_path.exists() or journal_path.is_symlink()

        config = await client.async_get_config()

        rows: list[PlannedEndpoint] = []

        for endpoint, rule in WRITE_RULES.items():
            status = "eligible"
            reason = "configuration-and-capability-verified"

            try:
                binding = hardware.get_binding(
                    endpoint,
                    metadata,
                )

                extract_setting(config, binding)

            except PermissionError:
                status = "blocked"
                reason = "capability-unavailable"

            except ValueError:
                status = "blocked"
                reason = "invalid-configuration"

            if (
                rule.risk is WriteRisk.SAME_VALUE_ONLY
                and profile is WriteProfile.WRITE_SAFE
            ):
                status = "excluded"
                reason = "extended-profile-required"

            elif recovery_pending:
                status = "blocked"
                reason = "pending-recovery"

            rows.append(
                {
                    "endpoint": endpoint,
                    "risk": rule.risk.value,
                    "status": status,
                    "reason": reason,
                }
            )

        if await client.async_get_device_identity() != expected_identity:
            raise PermissionError("Device identity changed during planning")

        if await client.async_get_device_metadata() != metadata:
            raise PermissionError("Device metadata changed during planning")

        summary = {
            "total": len(rows),
            "eligible": sum(row["status"] == "eligible" for row in rows),
            "blocked": sum(row["status"] == "blocked" for row in rows),
            "excluded": sum(row["status"] == "excluded" for row in rows),
        }

        return {
            "schema_version": 1,
            "operation": "write-dry-run",
            "profile": profile.value,
            "model": hardware.model,
            "vendor_version": hardware.version,
            "outcome": (
                "blocked" if recovery_pending or summary["blocked"] else "planned"
            ),
            "writes_performed": 0,
            "recovery_pending": recovery_pending,
            "summary": summary,
            "endpoints": rows,
        }
