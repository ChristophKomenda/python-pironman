"""Experimental device-bound recovery orchestration."""

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from conformance.device_lock import device_lock
from conformance.hardware_profiles import resolve_hardware_profile
from conformance.write_adapter import HardwareAdapter
from conformance.write_execution import _dispatch
from conformance.write_policy import WriteAuthorization
from conformance.write_recovery import (
    RecoveryRecord,
    RecoveryStatus,
    load_recovery_record,
    recover_transaction,
)
from conformance.write_transaction import (
    RecoveryJournal,
    Setting,
    same_setting,
)
from pironman import PironmanClient


class InspectionStatus(StrEnum):
    """Read-only recovery inspection outcomes."""

    NO_PENDING_RECOVERY = "no-pending-recovery"
    ORIGINAL_OBSERVED = "original-observed"
    TARGET_OBSERVED = "target-observed"
    UNEXPECTED_STATE = "unexpected-state"


@dataclass(frozen=True, slots=True)
class RecoveryInspection:
    """Redacted recovery inspection result."""

    status: InspectionStatus
    endpoint: str | None
    recovery_pending: bool


async def _prepare_adapter(
    *,
    client: PironmanClient,
    expected_identity: str,
    record: RecoveryRecord,
) -> HardwareAdapter:
    """Resolve the recovery endpoint on the expected device."""

    if record.device_id != expected_identity:
        raise PermissionError("Recovery device mismatch")

    if await client.async_get_device_identity() != expected_identity:
        raise PermissionError("Device identity mismatch")

    metadata = await client.async_get_device_metadata()

    profile = resolve_hardware_profile(metadata)

    binding = profile.get_binding(
        record.endpoint,
        metadata,
    )

    adapter = HardwareAdapter(
        client=client,
        binding=binding,
        expected_identity=expected_identity,
        expected_model=profile.model,
        expected_version=profile.version,
    )

    await adapter.verify_device()

    return adapter


async def inspect_device_recovery(
    *,
    client: PironmanClient,
    expected_identity: str,
    state_directory: Path,
) -> RecoveryInspection:
    """Inspect pending recovery without modifying hardware."""

    with device_lock(
        state_directory,
        expected_identity,
    ) as journal_path:
        if await client.async_get_device_identity() != expected_identity:
            raise PermissionError("Device identity mismatch")

        if not (journal_path.exists() or journal_path.is_symlink()):
            return RecoveryInspection(
                status=InspectionStatus.NO_PENDING_RECOVERY,
                endpoint=None,
                recovery_pending=False,
            )

        record = load_recovery_record(journal_path)

        adapter = await _prepare_adapter(
            client=client,
            expected_identity=expected_identity,
            record=record,
        )

        current = await adapter.read()

        if same_setting(current, record.original):
            status = InspectionStatus.ORIGINAL_OBSERVED

        elif same_setting(current, record.target):
            status = InspectionStatus.TARGET_OBSERVED

        else:
            status = InspectionStatus.UNEXPECTED_STATE

        return RecoveryInspection(
            status=status,
            endpoint=record.endpoint,
            recovery_pending=True,
        )


async def execute_device_recovery(
    *,
    client: PironmanClient,
    expected_identity: str,
    state_directory: Path,
    authorization: WriteAuthorization,
    exclusive_access_confirmed: bool = False,
    pending_requests_resolved: bool = False,
    synchronous_vendor_writes_confirmed: bool = False,
) -> RecoveryStatus:
    """Experimental recovery under the shared device lock.

    External exclusivity and vendor request completion
    remain independently established caller prerequisites.

    This interface is not exposed through the live CLI.
    """

    if exclusive_access_confirmed is not True:
        raise PermissionError("Exclusive external access required")

    if pending_requests_resolved is not True:
        raise PermissionError("Pending vendor requests unresolved")

    if synchronous_vendor_writes_confirmed is not True:
        raise PermissionError("Vendor completion contract unverified")

    with device_lock(
        state_directory,
        expected_identity,
    ) as journal_path:
        record = load_recovery_record(journal_path)

        adapter = await _prepare_adapter(
            client=client,
            expected_identity=expected_identity,
            record=record,
        )

        async def guarded_restore(value: Setting) -> None:
            if not same_setting(value, record.original):
                raise PermissionError("Recovery may restore only the original value")

            await _dispatch(adapter, value)

        return await recover_transaction(
            journal=RecoveryJournal(journal_path),
            read_identity=client.async_get_device_identity,
            read=adapter.read,
            write=guarded_restore,
            authorization=authorization,
            capability_confirmed=True,
            exclusive_access_confirmed=True,
            pending_requests_resolved=True,
        )
