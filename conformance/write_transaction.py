"""Transport-independent write transactions with recovery evidence."""

import json
import os
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from conformance.write_contracts import validate_write_value
from conformance.write_policy import (
    WriteAuthorization,
    authorize_write,
)

type Setting = bool | int | str | list[str]
type Reader = Callable[[], Awaitable[Setting]]
type Writer = Callable[[Setting], Awaitable[None]]


class TransactionStatus(StrEnum):
    """Distinguish test outcomes from recovery outcomes."""

    PASSED = "passed"
    FAILED_RESTORED = "failed-restored"
    RECOVERY_REQUIRED = "recovery-required"


@dataclass(frozen=True)
class TransactionResult:
    """Result without exposing hardware configuration values."""

    endpoint: str
    status: TransactionStatus
    write_verified: bool
    restoration_verified: bool


def same_setting(first: Setting, second: Setting) -> bool:
    """Avoid treating boolean and integer settings as equal."""
    return type(first) is type(second) and first == second


def validate_setting(value: Setting) -> None:
    """Accept only supported serializable setting types."""
    if type(value) in (bool, int, str):
        return

    if type(value) is list and all(type(item) is str for item in value):
        return

    raise ValueError("Unsupported setting type")


def sync_directory(path: Path) -> None:
    """Persist directory metadata on supported Linux filesystems."""
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


@dataclass(frozen=True)
class RecoveryJournal:
    """Persist the original setting before attempting a write."""

    path: Path

    def create(
        self,
        *,
        device_id: str,
        endpoint: str,
        original: Setting,
        target: Setting,
    ) -> None:
        """Create an exclusive, durable recovery record."""
        if not device_id.strip():
            raise ValueError("Verified device identity required")

        validate_setting(original)
        validate_setting(target)

        data = {
            "schema_version": 1,
            "device_id": device_id,
            "endpoint": endpoint,
            "original": original,
            "target": target,
        }

        encoded = json.dumps(
            data,
            sort_keys=True,
            allow_nan=False,
        ).encode("utf-8")

        fd = os.open(
            self.path,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL,
            0o600,
        )

        with os.fdopen(fd, "wb") as file:
            file.write(encoded)
            file.flush()
            os.fsync(file.fileno())

        sync_directory(self.path.parent)

        if self.path.read_bytes() != encoded:
            raise OSError("Recovery journal verification failed")

    def complete(self) -> None:
        """Remove the journal after verified restoration."""
        self.path.unlink()
        sync_directory(self.path.parent)


async def execute_transaction(
    *,
    device_id: str,
    endpoint: str,
    target: Setting,
    read: Reader,
    write: Writer,
    authorization: WriteAuthorization,
    capability_confirmed: bool,
    journal: RecoveryJournal,
) -> TransactionResult:
    """Execute one authorized operation and restore its original value.

    Callers must verify device identity, validate endpoint-specific
    values and ensure exclusive device access before using this engine.

    Cancellation leaves the recovery record intact.
    """
    validate_write_value(endpoint, target)

    original = await read()
    validate_write_value(endpoint, original)

    # Check all prerequisites before persisting a journal.
    # No hardware writes are allowed at this stage.
    authorize_write(
        endpoint,
        authorization,
        capability_confirmed=capability_confirmed,
        snapshot_verified=True,
        same_value=same_setting(original, target),
    )

    journal.create(
        device_id=device_id,
        endpoint=endpoint,
        original=original,
        target=target,
    )

    write_verified = False

    try:
        # Detect changes between snapshot and execution.
        if not same_setting(await read(), original):
            return TransactionResult(
                endpoint,
                TransactionStatus.RECOVERY_REQUIRED,
                False,
                False,
            )

        await write(target)
        write_verified = same_setting(await read(), target)

        if not write_verified:
            # An acknowledged request without the expected readback
            # may still be pending. Preserve recovery evidence and
            # avoid additional writes until its state is resolved.
            return TransactionResult(
                endpoint,
                TransactionStatus.RECOVERY_REQUIRED,
                False,
                False,
            )

    except Exception:
        # A timed-out request may still be pending at the vendor.
        # Do not attempt another write or clear recovery evidence.
        return TransactionResult(
            endpoint,
            TransactionStatus.RECOVERY_REQUIRED,
            False,
            False,
        )

    try:
        current = await read()

        if not same_setting(current, original):
            if not same_setting(current, target):
                # Unexpected state: do not overwrite blindly.
                return TransactionResult(
                    endpoint,
                    TransactionStatus.RECOVERY_REQUIRED,
                    write_verified,
                    False,
                )

            await write(original)

        if not same_setting(await read(), original):
            return TransactionResult(
                endpoint,
                TransactionStatus.RECOVERY_REQUIRED,
                write_verified,
                False,
            )

    except Exception:
        return TransactionResult(
            endpoint,
            TransactionStatus.RECOVERY_REQUIRED,
            write_verified,
            False,
        )

    journal.complete()

    return TransactionResult(
        endpoint,
        (
            TransactionStatus.PASSED
            if write_verified
            else TransactionStatus.FAILED_RESTORED
        ),
        write_verified,
        True,
    )
