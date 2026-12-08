"""Exercise SDK write execution exclusively with mocks."""

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from conformance.device_lock import device_lock
from conformance.write_execution import execute_hardware_transaction
from conformance.write_policy import (
    WriteAuthorization,
    WriteProfile,
)
from conformance.write_transaction import (
    Setting,
    TransactionStatus,
)
from pironman import PironmanClient
from pironman.device import PironmanDeviceInfo

IDENTITY = "00:11:22:33:44:55"

SAFE = WriteAuthorization(
    profile=WriteProfile.WRITE_SAFE,
    allow_writes=True,
    dry_run=False,
)

FULL = WriteAuthorization(
    profile=WriteProfile.WRITE_FULL,
    allow_writes=True,
    dry_run=False,
)

CASES: list[tuple[str, str, str, Setting, Setting]] = [
    (
        "set-fan-mode",
        "gpio_fan_mode",
        "async_set_fan_mode",
        3,
        3,
    ),
    (
        "set-fan-led",
        "gpio_fan_led",
        "async_set_fan_led",
        "follow",
        "off",
    ),
    (
        "set-rgb-enable",
        "rgb_enable",
        "async_set_rgb_enabled",
        True,
        False,
    ),
    (
        "set-rgb-color",
        "rgb_color",
        "async_set_rgb_color",
        "#123456",
        "#654321",
    ),
    (
        "set-rgb-brightness",
        "rgb_brightness",
        "async_set_rgb_brightness",
        25,
        50,
    ),
    (
        "set-rgb-style",
        "rgb_style",
        "async_set_rgb_style",
        "solid",
        "breathing",
    ),
    (
        "set-rgb-speed",
        "rgb_speed",
        "async_set_rgb_speed",
        25,
        50,
    ),
    (
        "set-oled-enable",
        "oled_enable",
        "async_set_oled_enabled",
        True,
        False,
    ),
    (
        "set-oled-rotation",
        "oled_rotation",
        "async_set_oled_rotation",
        0,
        180,
    ),
    (
        "set-oled-pages",
        "oled_pages",
        "async_set_oled_pages",
        ["mix"],
        ["ips"],
    ),
    (
        "set-oled-sleep-timeout",
        "oled_sleep_timeout",
        "async_set_oled_sleep_timeout",
        60,
        120,
    ),
]


def make_client(
    field: str,
    method: str,
    original: Setting,
) -> tuple[MagicMock, dict[str, Setting]]:
    client = MagicMock(spec=PironmanClient)

    state = {field: original}

    client.async_get_device_identity = AsyncMock(return_value=IDENTITY)

    client.async_get_device_metadata = AsyncMock(
        return_value=PironmanDeviceInfo(
            name="Pironman",
            model="max",
            model_id="pironman5-max",
            version="1.3.21",
            device_uid=None,
            peripherals=frozenset(
                {
                    "ws2812",
                    "oled",
                    "oled_sleep",
                    "gpio_fan_mode",
                    "gpio_fan_led",
                }
            ),
        )
    )

    async def read_config() -> dict[str, object]:
        return {"system": state.copy()}

    async def write(value: Setting) -> dict[str, bool]:
        state[field] = value
        return {"status": True}

    client.async_get_config = AsyncMock(side_effect=read_config)

    setattr(
        client,
        method,
        AsyncMock(side_effect=write),
    )

    return client, state


@pytest.mark.parametrize(
    ("endpoint", "field", "method", "original", "target"),
    CASES,
)
async def test_all_sdk_dispatch_paths(
    tmp_path: Path,
    endpoint: str,
    field: str,
    method: str,
    original: Setting,
    target: Setting,
) -> None:
    client, state = make_client(
        field,
        method,
        original,
    )

    result = await execute_hardware_transaction(
        client=client,
        expected_identity=IDENTITY,
        endpoint=endpoint,
        target=target,
        state_directory=tmp_path / "state",
        authorization=FULL,
        exclusive_access_confirmed=True,
        synchronous_vendor_writes_confirmed=True,
    )

    assert result.status is TransactionStatus.PASSED
    assert result.restoration_verified
    assert state[field] == original

    setter = getattr(client, method)

    if endpoint == "set-fan-mode":
        setter.assert_awaited_once_with(original)
    else:
        assert setter.await_count == 2

        assert setter.await_args_list[0].args == (target,)
        assert setter.await_args_list[1].args == (original,)

    assert not list((tmp_path / "state").glob("*.recovery.json"))


@pytest.mark.parametrize(
    ("exclusive", "synchronous"),
    [
        (False, True),
        (True, False),
        (False, False),
    ],
)
async def test_missing_execution_prerequisites(
    tmp_path: Path,
    exclusive: bool,
    synchronous: bool,
) -> None:
    client, _ = make_client(
        "rgb_brightness",
        "async_set_rgb_brightness",
        25,
    )

    with pytest.raises(PermissionError):
        await execute_hardware_transaction(
            client=client,
            expected_identity=IDENTITY,
            endpoint="set-rgb-brightness",
            target=50,
            state_directory=tmp_path / "state",
            authorization=SAFE,
            exclusive_access_confirmed=exclusive,
            synchronous_vendor_writes_confirmed=synchronous,
        )

    client.async_set_rgb_brightness.assert_not_called()


async def test_pending_recovery_blocks_execution(
    tmp_path: Path,
) -> None:
    directory = tmp_path / "state"

    with device_lock(directory, IDENTITY) as journal:
        journal.write_text("unresolved recovery")

    client, _ = make_client(
        "rgb_brightness",
        "async_set_rgb_brightness",
        25,
    )

    with pytest.raises(PermissionError):
        await execute_hardware_transaction(
            client=client,
            expected_identity=IDENTITY,
            endpoint="set-rgb-brightness",
            target=50,
            state_directory=directory,
            authorization=SAFE,
            exclusive_access_confirmed=True,
            synchronous_vendor_writes_confirmed=True,
        )

    client.async_set_rgb_brightness.assert_not_called()


async def test_read_only_default(
    tmp_path: Path,
) -> None:
    client, _ = make_client(
        "rgb_brightness",
        "async_set_rgb_brightness",
        25,
    )

    with pytest.raises(PermissionError):
        await execute_hardware_transaction(
            client=client,
            expected_identity=IDENTITY,
            endpoint="set-rgb-brightness",
            target=50,
            state_directory=tmp_path / "state",
            authorization=WriteAuthorization(),
            exclusive_access_confirmed=True,
            synchronous_vendor_writes_confirmed=True,
        )

    client.async_set_rgb_brightness.assert_not_called()


async def test_fan_change_denied(
    tmp_path: Path,
) -> None:
    client, _ = make_client(
        "gpio_fan_mode",
        "async_set_fan_mode",
        3,
    )

    with pytest.raises(PermissionError):
        await execute_hardware_transaction(
            client=client,
            expected_identity=IDENTITY,
            endpoint="set-fan-mode",
            target=0,
            state_directory=tmp_path / "state",
            authorization=FULL,
            exclusive_access_confirmed=True,
            synchronous_vendor_writes_confirmed=True,
        )

    client.async_set_fan_mode.assert_not_called()


async def test_timeout_preserves_recovery(
    tmp_path: Path,
) -> None:
    client, _ = make_client(
        "rgb_brightness",
        "async_set_rgb_brightness",
        25,
    )

    client.async_set_rgb_brightness.side_effect = TimeoutError

    result = await execute_hardware_transaction(
        client=client,
        expected_identity=IDENTITY,
        endpoint="set-rgb-brightness",
        target=50,
        state_directory=tmp_path / "state",
        authorization=SAFE,
        exclusive_access_confirmed=True,
        synchronous_vendor_writes_confirmed=True,
    )

    assert result.status is TransactionStatus.RECOVERY_REQUIRED

    client.async_set_rgb_brightness.assert_awaited_once()

    assert len(list((tmp_path / "state").glob("*.recovery.json"))) == 1
