"""Explicit recovery of interrupted write transactions."""

import json
import os
import stat
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import cast

from conformance.write_contracts import validate_write_value
from conformance.write_policy import (
    WriteAuthorization,
    authorize_write,
)
from conformance.write_transaction import (
    Reader,
    RecoveryJournal,
    Setting,
    Writer,
    same_setting,
)

type IdentityReader = Callable[[], Awaitable[str | None]]

MAX_JOURNAL_SIZE = 65536


class RecoveryStatus(StrEnum):
    """Distinguish verified and unresolved recovery."""

    RESTORED = "restored"
    ALREADY_RESTORED = "already-restored"
    IDENTITY_MISMATCH = "identity-mismatch"
    UNEXPECTED_STATE = "unexpected-state"
    RECOVERY_REQUIRED = "recovery-required"


@dataclass(frozen=True)
class RecoveryRecord:
    """Validated version-one recovery record."""

    device_id: str
    endpoint: str
    original: Setting
    target: Setting


def load_recovery_record(path: Path) -> RecoveryRecord:
    """Load a restricted regular file without following symlinks."""
    fd = os.open(
        path,
        os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
    )

    with os.fdopen(fd, "rb") as file:
        metadata = os.fstat(file.fileno())

        if not stat.S_ISREG(metadata.st_mode):
            raise ValueError("Recovery record must be a regular file")

        if metadata.st_uid != os.getuid():
            raise PermissionError("Unexpected recovery file owner")

        if stat.S_IMODE(metadata.st_mode) != 0o600:
            raise PermissionError("Unsafe recovery file permissions")

        if metadata.st_size > MAX_JOURNAL_SIZE:
            raise ValueError("Recovery record exceeds size limit")

        raw = file.read(MAX_JOURNAL_SIZE + 1)

    if len(raw) > MAX_JOURNAL_SIZE:
        raise ValueError("Recovery record exceeds size limit")

    data = json.loads(raw)

    if not isinstance(data, dict):
        raise ValueError("Invalid recovery record")

    expected = {
        "schema_version",
        "device_id",
        "endpoint",
        "original",
        "target",
    }

    if set(data) != expected:
        raise ValueError("Invalid recovery record fields")

    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("Unsupported recovery schema")

    device_id = data["device_id"]
    endpoint = data["endpoint"]

    if not isinstance(device_id, str) or not device_id.strip():
        raise ValueError("Missing recovery device identity")

    if not isinstance(endpoint, str):
        raise ValueError("Invalid recovery endpoint")

    original = cast(Setting, data["original"])
    target = cast(Setting, data["target"])

    validate_write_value(endpoint, original)
    validate_write_value(endpoint, target)

    if endpoint == "set-fan-mode" and not same_setting(original, target):
        raise ValueError("Fan mode changes are prohibited")

    return RecoveryRecord(
        device_id=device_id,
        endpoint=endpoint,
        original=original,
        target=target,
    )


async def recover_transaction(
    *,
    journal: RecoveryJournal,
    read_identity: IdentityReader,
    read: Reader,
    write: Writer,
    authorization: WriteAuthorization,
    capability_confirmed: bool = False,
    exclusive_access_confirmed: bool = False,
    pending_requests_resolved: bool = False,
) -> RecoveryStatus:
    """Recover one interrupted transaction.

    The caller must independently verify exclusive device access,
    capability information and resolution of pending vendor requests.

    This foundation is not a live hardware recovery interface.
    """
    if exclusive_access_confirmed is not True:
        raise PermissionError("Exclusive device access required")

    if pending_requests_resolved is not True:
        raise PermissionError("Pending request state unresolved")

    record = load_recovery_record(journal.path)

    authorize_write(
        record.endpoint,
        authorization,
        capability_confirmed=capability_confirmed,
        snapshot_verified=True,
        same_value=same_setting(
            record.original,
            record.target,
        ),
    )

    try:
        if await read_identity() != record.device_id:
            return RecoveryStatus.IDENTITY_MISMATCH

        current = await read()
        validate_write_value(record.endpoint, current)

        if same_setting(current, record.original):
            status = RecoveryStatus.ALREADY_RESTORED

        elif same_setting(current, record.target):
            if await read_identity() != record.device_id:
                return RecoveryStatus.IDENTITY_MISMATCH

            if not same_setting(await read(), current):
                return RecoveryStatus.UNEXPECTED_STATE

            await write(record.original)
            status = RecoveryStatus.RESTORED

        else:
            return RecoveryStatus.UNEXPECTED_STATE

        if await read_identity() != record.device_id:
            return RecoveryStatus.IDENTITY_MISMATCH

        if not same_setting(await read(), record.original):
            return RecoveryStatus.RECOVERY_REQUIRED

    except Exception:
        return RecoveryStatus.RECOVERY_REQUIRED

    journal.complete()

    return status
