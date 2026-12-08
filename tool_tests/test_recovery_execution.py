"""Simulated SDK recovery orchestration tests."""

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from conformance.device_lock import (
    DeviceBusyError,
    device_lock,
)
from conformance.recovery_execution import (
    InspectionStatus,
    execute_device_recovery,
    inspect_device_recovery,
)
from conformance.write_policy import (
    WriteAuthorization,
    WriteProfile,
)
from conformance.write_recovery import RecoveryStatus
from conformance.write_transaction import RecoveryJournal
from pironman import PironmanClient
from pironman.device import PironmanDeviceInfo

IDENTITY = "00:11:22:33:44:55"

SAFE = WriteAuthorization(
    profile=WriteProfile.WRITE_SAFE,
    allow_writes=True,
    dry_run=False,
)


@pytest.fixture
def client() -> MagicMock:
    device = MagicMock(spec=PironmanClient)

    state = {"rgb_brightness": 50}

    device.async_get_device_identity = AsyncMock(return_value=IDENTITY)

    device.async_get_device_metadata = AsyncMock(
        return_value=PironmanDeviceInfo(
            name="Pironman",
            model="max",
            model_id="pironman5-max",
            version="1.3.21",
            device_uid=None,
            peripherals=frozenset({"ws2812"}),
        )
    )

    async def get_config() -> dict[str, object]:
        return {"system": state.copy()}

    async def set_brightness(
        value: int,
    ) -> dict[str, bool]:
        state["rgb_brightness"] = value
        return {"status": True}

    device.async_get_config = AsyncMock(side_effect=get_config)

    device.async_set_rgb_brightness = AsyncMock(side_effect=set_brightness)

    return device


@pytest.fixture
def directory(tmp_path: Path) -> Path:
    return tmp_path / "state"


def create_record(
    directory: Path,
    identity: str = IDENTITY,
) -> Path:

    with device_lock(
        directory,
        IDENTITY,
    ) as journal_path:
        RecoveryJournal(journal_path).create(
            device_id=identity,
            endpoint="set-rgb-brightness",
            original=25,
            target=50,
        )

        return journal_path


async def inspect(
    client: MagicMock,
    directory: Path,
) -> InspectionStatus:

    result = await inspect_device_recovery(
        client=client,
        expected_identity=IDENTITY,
        state_directory=directory,
    )

    return result.status


async def recover(
    client: MagicMock,
    directory: Path,
    authorization: WriteAuthorization = SAFE,
    exclusive: bool = True,
    resolved: bool = True,
    synchronous: bool = True,
) -> RecoveryStatus:

    return await execute_device_recovery(
        client=client,
        expected_identity=IDENTITY,
        state_directory=directory,
        authorization=authorization,
        exclusive_access_confirmed=exclusive,
        pending_requests_resolved=resolved,
        synchronous_vendor_writes_confirmed=synchronous,
    )


async def test_no_pending_recovery(
    client: MagicMock,
    directory: Path,
) -> None:

    assert await inspect(client, directory) is InspectionStatus.NO_PENDING_RECOVERY

    client.async_set_rgb_brightness.assert_not_called()


async def test_target_inspection_is_read_only(
    client: MagicMock,
    directory: Path,
) -> None:

    journal = create_record(directory)

    original = journal.read_bytes()

    assert await inspect(client, directory) is InspectionStatus.TARGET_OBSERVED

    assert journal.read_bytes() == original

    client.async_set_rgb_brightness.assert_not_called()


async def test_original_observed_retains_journal(
    client: MagicMock,
    directory: Path,
) -> None:

    journal = create_record(directory)

    client.async_get_config.side_effect = None
    client.async_get_config.return_value = {"system": {"rgb_brightness": 25}}

    assert await inspect(client, directory) is InspectionStatus.ORIGINAL_OBSERVED

    assert journal.exists()

    client.async_set_rgb_brightness.assert_not_called()


async def test_unexpected_state_inspection(
    client: MagicMock,
    directory: Path,
) -> None:

    journal = create_record(directory)

    client.async_get_config.side_effect = None
    client.async_get_config.return_value = {"system": {"rgb_brightness": 75}}

    assert await inspect(client, directory) is InspectionStatus.UNEXPECTED_STATE

    assert journal.exists()

    client.async_set_rgb_brightness.assert_not_called()


async def test_verified_recovery(
    client: MagicMock,
    directory: Path,
) -> None:

    journal = create_record(directory)

    assert await recover(client, directory) is RecoveryStatus.RESTORED

    client.async_set_rgb_brightness.assert_awaited_once_with(25)

    assert not journal.exists()


async def test_recovery_identity_mismatch(
    client: MagicMock,
    directory: Path,
) -> None:

    journal = create_record(
        directory,
        identity="00:11:22:33:44:66",
    )

    with pytest.raises(PermissionError):
        await recover(client, directory)

    assert journal.exists()

    client.async_set_rgb_brightness.assert_not_called()


async def test_connected_device_mismatch(
    client: MagicMock,
    directory: Path,
) -> None:

    journal = create_record(directory)

    client.async_get_device_identity.return_value = "00:11:22:33:44:66"

    with pytest.raises(PermissionError):
        await inspect(client, directory)

    assert journal.exists()

    client.async_set_rgb_brightness.assert_not_called()


@pytest.mark.parametrize(
    ("exclusive", "resolved", "synchronous"),
    [
        (False, True, True),
        (True, False, True),
        (True, True, False),
    ],
)
async def test_missing_prerequisites(
    client: MagicMock,
    directory: Path,
    exclusive: bool,
    resolved: bool,
    synchronous: bool,
) -> None:

    journal = create_record(directory)

    with pytest.raises(PermissionError):
        await recover(
            client,
            directory,
            exclusive=exclusive,
            resolved=resolved,
            synchronous=synchronous,
        )

    assert journal.exists()

    client.async_set_rgb_brightness.assert_not_called()


async def test_recovery_authorization_required(
    client: MagicMock,
    directory: Path,
) -> None:

    journal = create_record(directory)

    with pytest.raises(PermissionError):
        await recover(
            client,
            directory,
            authorization=WriteAuthorization(),
        )

    assert journal.exists()

    client.async_set_rgb_brightness.assert_not_called()


async def test_shared_device_lock(
    client: MagicMock,
    directory: Path,
) -> None:

    create_record(directory)

    with device_lock(directory, IDENTITY):
        with pytest.raises(DeviceBusyError):
            await recover(client, directory)

        with pytest.raises(DeviceBusyError):
            await inspect(client, directory)

    client.async_set_rgb_brightness.assert_not_called()


async def test_recovery_timeout_retains_journal(
    client: MagicMock,
    directory: Path,
) -> None:

    journal = create_record(directory)

    client.async_set_rgb_brightness.side_effect = TimeoutError

    assert await recover(client, directory) is RecoveryStatus.RECOVERY_REQUIRED

    assert journal.exists()

    client.async_set_rgb_brightness.assert_awaited_once()


async def test_unsupported_version(
    client: MagicMock,
    directory: Path,
) -> None:

    journal = create_record(directory)

    client.async_get_device_metadata.return_value = PironmanDeviceInfo(
        name="Pironman",
        model="max",
        model_id=None,
        version="1.3.22",
        device_uid=None,
        peripherals=frozenset({"ws2812"}),
    )

    with pytest.raises(PermissionError):
        await recover(client, directory)

    assert journal.exists()

    client.async_set_rgb_brightness.assert_not_called()


async def test_missing_recovery_record(
    client: MagicMock,
    directory: Path,
) -> None:

    with pytest.raises(FileNotFoundError):
        await recover(client, directory)

    client.async_set_rgb_brightness.assert_not_called()
