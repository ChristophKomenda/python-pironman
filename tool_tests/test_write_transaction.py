"""Test write transactions without physical hardware."""

import asyncio
import json
import stat
from pathlib import Path

import pytest

from conformance.write_policy import (
    WriteAuthorization,
    WriteProfile,
)
from conformance.write_transaction import (
    RecoveryJournal,
    Setting,
    TransactionStatus,
    execute_transaction,
    same_setting,
)

SAFE = WriteAuthorization(
    profile=WriteProfile.WRITE_SAFE,
    allow_writes=True,
    dry_run=False,
)


class SimulatedDevice:
    """Minimal transport-independent test device."""

    def __init__(self) -> None:
        self.value: Setting = 25
        self.writes: list[Setting] = []
        self.fail_write = False
        self.fail_restore = False
        self.cancel_write = False
        self.unexpected_value = False
        self.ignore_write = False

    async def read(self) -> Setting:
        return self.value

    async def write(self, value: Setting) -> None:
        self.writes.append(value)

        if self.fail_restore and value == 25:
            raise OSError("Simulated restore failure")

        if self.ignore_write:
            return

        self.value = 99 if self.unexpected_value else value

        if self.cancel_write:
            raise asyncio.CancelledError

        if self.fail_write and value == 50:
            raise TimeoutError("Ambiguous write timeout")


async def run(
    device: SimulatedDevice,
    journal: RecoveryJournal,
    authorization: WriteAuthorization = SAFE,
    capability_confirmed: bool = True,
    endpoint: str = "set-rgb-brightness",
    target: Setting = 50,
) -> TransactionStatus:
    result = await execute_transaction(
        device_id="simulated-device",
        endpoint=endpoint,
        target=target,
        read=device.read,
        write=device.write,
        authorization=authorization,
        capability_confirmed=capability_confirmed,
        journal=journal,
    )
    return result.status


def test_strict_value_comparison() -> None:
    assert not same_setting(True, 1)
    assert same_setting(25, 25)


@pytest.mark.asyncio
async def test_successful_transaction(tmp_path: Path) -> None:
    device = SimulatedDevice()
    journal = RecoveryJournal(tmp_path / "recovery.json")

    assert await run(device, journal) is TransactionStatus.PASSED
    assert device.value == 25
    assert device.writes == [50, 25]
    assert not journal.path.exists()


@pytest.mark.asyncio
async def test_default_read_only(tmp_path: Path) -> None:
    device = SimulatedDevice()
    journal = RecoveryJournal(tmp_path / "recovery.json")

    with pytest.raises(PermissionError):
        await run(device, journal, WriteAuthorization())

    assert not device.writes
    assert not journal.path.exists()


@pytest.mark.asyncio
async def test_unknown_capability(tmp_path: Path) -> None:
    device = SimulatedDevice()
    journal = RecoveryJournal(tmp_path / "recovery.json")

    with pytest.raises(PermissionError):
        await run(device, journal, capability_confirmed=False)

    assert not device.writes
    assert not journal.path.exists()


@pytest.mark.asyncio
async def test_ambiguous_write_failure(tmp_path: Path) -> None:
    device = SimulatedDevice()
    device.fail_write = True

    journal = RecoveryJournal(tmp_path / "recovery.json")

    assert await run(device, journal) is TransactionStatus.RECOVERY_REQUIRED
    assert device.value == 50
    assert device.writes == [50]
    assert journal.path.exists()


@pytest.mark.asyncio
async def test_failed_restore_retains_journal(
    tmp_path: Path,
) -> None:
    device = SimulatedDevice()
    device.fail_restore = True

    journal = RecoveryJournal(tmp_path / "recovery.json")

    assert await run(device, journal) is TransactionStatus.RECOVERY_REQUIRED

    record = json.loads(journal.path.read_text())

    assert record["original"] == 25
    assert record["target"] == 50
    assert record["device_id"] == "simulated-device"
    assert stat.S_IMODE(journal.path.stat().st_mode) == 0o600


@pytest.mark.asyncio
async def test_cancelled_write_retains_journal(
    tmp_path: Path,
) -> None:
    device = SimulatedDevice()
    device.cancel_write = True

    journal = RecoveryJournal(tmp_path / "recovery.json")

    with pytest.raises(asyncio.CancelledError):
        await run(device, journal)

    assert journal.path.exists()
    assert device.writes == [50]


@pytest.mark.asyncio
async def test_existing_recovery_blocks_write(
    tmp_path: Path,
) -> None:
    device = SimulatedDevice()
    journal = RecoveryJournal(tmp_path / "recovery.json")

    journal.path.write_text("pending recovery")

    with pytest.raises(FileExistsError):
        await run(device, journal)

    assert not device.writes
    assert journal.path.read_text() == "pending recovery"


@pytest.mark.asyncio
async def test_unexpected_state_not_overwritten(
    tmp_path: Path,
) -> None:
    device = SimulatedDevice()
    device.unexpected_value = True

    journal = RecoveryJournal(tmp_path / "recovery.json")

    assert await run(device, journal) is TransactionStatus.RECOVERY_REQUIRED
    assert device.value == 99
    assert device.writes == [50]
    assert journal.path.exists()


@pytest.mark.asyncio
async def test_ignored_write_is_not_success(
    tmp_path: Path,
) -> None:
    device = SimulatedDevice()
    device.ignore_write = True

    journal = RecoveryJournal(tmp_path / "recovery.json")

    assert await run(device, journal) is TransactionStatus.RECOVERY_REQUIRED
    assert device.value == 25
    assert device.writes == [50]
    assert journal.path.exists()


@pytest.mark.asyncio
async def test_same_value_fan_policy(tmp_path: Path) -> None:
    device = SimulatedDevice()
    device.value = 3

    full = WriteAuthorization(
        profile=WriteProfile.WRITE_FULL,
        allow_writes=True,
        dry_run=False,
    )

    journal = RecoveryJournal(tmp_path / "recovery.json")

    with pytest.raises(PermissionError):
        await run(
            device,
            journal,
            full,
            endpoint="set-fan-mode",
            target=2,
        )

    assert not device.writes

    assert (
        await run(
            device,
            journal,
            full,
            endpoint="set-fan-mode",
            target=3,
        )
        is TransactionStatus.PASSED
    )

    assert device.writes == [3]


def test_empty_device_identity(tmp_path: Path) -> None:
    journal = RecoveryJournal(tmp_path / "recovery.json")

    with pytest.raises(ValueError):
        journal.create(
            device_id="",
            endpoint="set-rgb-brightness",
            original=25,
            target=50,
        )

    assert not journal.path.exists()
