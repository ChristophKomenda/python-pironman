"""Persistent recovery tests using simulated hardware."""

import asyncio
import json
from pathlib import Path

import pytest

from conformance.write_policy import (
    WriteAuthorization,
    WriteProfile,
)
from conformance.write_recovery import (
    RecoveryStatus,
    load_recovery_record,
    recover_transaction,
)
from conformance.write_transaction import (
    RecoveryJournal,
    Setting,
)

SAFE = WriteAuthorization(
    profile=WriteProfile.WRITE_SAFE,
    allow_writes=True,
    dry_run=False,
)


class Device:
    """Simulated device after an interrupted transaction."""

    def __init__(self) -> None:
        self.value: Setting = 50
        self.identity = "device-a"
        self.writes: list[Setting] = []
        self.fail = False
        self.cancel = False
        self.ignore = False

    async def read_identity(self) -> str:
        return self.identity

    async def read(self) -> Setting:
        return self.value

    async def write(self, value: Setting) -> None:
        self.writes.append(value)

        if self.cancel:
            raise asyncio.CancelledError

        if self.fail:
            raise TimeoutError("Simulated recovery timeout")

        if not self.ignore:
            self.value = value


@pytest.fixture
def journal(tmp_path: Path) -> RecoveryJournal:
    record = RecoveryJournal(tmp_path / "recovery.json")

    record.create(
        device_id="device-a",
        endpoint="set-rgb-brightness",
        original=25,
        target=50,
    )
    return record


async def recover(
    device: Device,
    journal: RecoveryJournal,
    authorization: WriteAuthorization = SAFE,
    exclusive: bool = True,
    resolved: bool = True,
    capability: bool = True,
) -> RecoveryStatus:
    return await recover_transaction(
        journal=journal,
        read_identity=device.read_identity,
        read=device.read,
        write=device.write,
        authorization=authorization,
        capability_confirmed=capability,
        exclusive_access_confirmed=exclusive,
        pending_requests_resolved=resolved,
    )


async def test_restore(
    journal: RecoveryJournal,
) -> None:
    device = Device()

    assert await recover(device, journal) is RecoveryStatus.RESTORED

    assert device.value == 25
    assert device.writes == [25]
    assert not journal.path.exists()


async def test_already_restored(
    journal: RecoveryJournal,
) -> None:
    device = Device()
    device.value = 25

    assert await recover(device, journal) is RecoveryStatus.ALREADY_RESTORED

    assert not device.writes
    assert not journal.path.exists()


async def test_identity_mismatch(
    journal: RecoveryJournal,
) -> None:
    device = Device()
    device.identity = "device-b"

    assert await recover(device, journal) is RecoveryStatus.IDENTITY_MISMATCH

    assert not device.writes
    assert journal.path.exists()


async def test_unexpected_state(
    journal: RecoveryJournal,
) -> None:
    device = Device()
    device.value = 75

    assert await recover(device, journal) is RecoveryStatus.UNEXPECTED_STATE

    assert not device.writes
    assert journal.path.exists()


async def test_unresolved_request(
    journal: RecoveryJournal,
) -> None:
    device = Device()

    with pytest.raises(PermissionError):
        await recover(device, journal, resolved=False)

    assert not device.writes
    assert journal.path.exists()


async def test_exclusive_access_required(
    journal: RecoveryJournal,
) -> None:
    device = Device()

    with pytest.raises(PermissionError):
        await recover(device, journal, exclusive=False)

    assert not device.writes


async def test_default_authorization(
    journal: RecoveryJournal,
) -> None:
    device = Device()

    with pytest.raises(PermissionError):
        await recover(
            device,
            journal,
            authorization=WriteAuthorization(),
        )

    assert not device.writes


async def test_capability_required(
    journal: RecoveryJournal,
) -> None:
    device = Device()

    with pytest.raises(PermissionError):
        await recover(device, journal, capability=False)

    assert not device.writes


async def test_failed_recovery(
    journal: RecoveryJournal,
) -> None:
    device = Device()
    device.fail = True

    assert await recover(device, journal) is RecoveryStatus.RECOVERY_REQUIRED

    assert journal.path.exists()
    assert device.writes == [25]


async def test_ignored_recovery(
    journal: RecoveryJournal,
) -> None:
    device = Device()
    device.ignore = True

    assert await recover(device, journal) is RecoveryStatus.RECOVERY_REQUIRED

    assert journal.path.exists()


async def test_cancelled_recovery(
    journal: RecoveryJournal,
) -> None:
    device = Device()
    device.cancel = True

    with pytest.raises(asyncio.CancelledError):
        await recover(device, journal)

    assert journal.path.exists()


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("schema_version", 2),
        ("schema_version", True),
        ("endpoint", "shutdown"),
        ("original", 101),
        ("target", False),
        ("device_id", ""),
    ],
)
def test_invalid_record(
    journal: RecoveryJournal,
    key: str,
    value: object,
) -> None:
    data = json.loads(journal.path.read_text())
    data[key] = value
    journal.path.write_text(json.dumps(data))

    with pytest.raises(ValueError):
        load_recovery_record(journal.path)


def test_invalid_permissions(
    journal: RecoveryJournal,
) -> None:
    journal.path.chmod(0o644)

    with pytest.raises(PermissionError):
        load_recovery_record(journal.path)


def test_symlink_rejected(
    journal: RecoveryJournal,
    tmp_path: Path,
) -> None:
    link = tmp_path / "linked.json"
    link.symlink_to(journal.path)

    with pytest.raises(OSError):
        load_recovery_record(link)


def test_invalid_fan_recovery(tmp_path: Path) -> None:
    journal = RecoveryJournal(tmp_path / "fan.json")

    journal.create(
        device_id="device-a",
        endpoint="set-fan-mode",
        original=3,
        target=0,
    )

    with pytest.raises(ValueError):
        load_recovery_record(journal.path)
