"""Verify redacted planning using simulated SDK clients."""

import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from conformance.device_lock import device_lock
from conformance.write_planning import build_write_plan
from conformance.write_policy import WriteProfile
from pironman import PironmanClient
from pironman.device import PironmanDeviceInfo

IDENTITY = "00:11:22:33:44:55"

CONFIG = {
    "system": {
        "gpio_fan_mode": 3,
        "gpio_fan_led": "follow",
        "rgb_enable": True,
        "rgb_color": "#123456",
        "rgb_brightness": 25,
        "rgb_style": "solid",
        "rgb_speed": 50,
        "oled_enable": True,
        "oled_rotation": 0,
        "oled_pages": ["mix"],
        "oled_sleep_timeout": 60,
    }
}


@pytest.fixture
def client() -> MagicMock:
    device = MagicMock(spec=PironmanClient)

    device.async_get_device_identity = AsyncMock(return_value=IDENTITY)

    device.async_get_device_metadata = AsyncMock(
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

    device.async_get_config = AsyncMock(return_value=CONFIG)

    return device


async def test_safe_profile(
    client: MagicMock,
    tmp_path: Path,
) -> None:
    report = await build_write_plan(
        client=client,
        expected_identity=IDENTITY,
        state_directory=tmp_path / "state",
        profile=WriteProfile.WRITE_SAFE,
    )

    assert report["summary"] == {
        "total": 11,
        "eligible": 10,
        "blocked": 0,
        "excluded": 1,
    }

    assert report["outcome"] == "planned"
    assert report["writes_performed"] == 0

    client.async_post.assert_not_called()

    assert not any(call[0].startswith("async_set_") for call in client.mock_calls)

    encoded = json.dumps(report)

    assert IDENTITY not in encoded
    assert "#123456" not in encoded


async def test_full_profile(
    client: MagicMock,
    tmp_path: Path,
) -> None:
    report = await build_write_plan(
        client=client,
        expected_identity=IDENTITY,
        state_directory=tmp_path / "state",
        profile=WriteProfile.WRITE_FULL,
    )

    assert report["summary"]["eligible"] == 11
    assert report["writes_performed"] == 0

    client.async_post.assert_not_called()


async def test_pending_recovery(
    client: MagicMock,
    tmp_path: Path,
) -> None:
    directory = tmp_path / "state"

    with device_lock(directory, IDENTITY) as journal:
        journal.write_text("pending recovery")

    report = await build_write_plan(
        client=client,
        expected_identity=IDENTITY,
        state_directory=directory,
        profile=WriteProfile.WRITE_FULL,
    )

    assert report["recovery_pending"]
    assert report["outcome"] == "blocked"
    assert report["summary"]["blocked"] == 11
    assert report["writes_performed"] == 0


async def test_invalid_configuration(
    client: MagicMock,
    tmp_path: Path,
) -> None:
    client.async_get_config.return_value = {}

    report = await build_write_plan(
        client=client,
        expected_identity=IDENTITY,
        state_directory=tmp_path / "state",
        profile=WriteProfile.WRITE_FULL,
    )

    assert report["outcome"] == "blocked"
    assert report["summary"]["blocked"] == 11


async def test_identity_mismatch(
    client: MagicMock,
    tmp_path: Path,
) -> None:
    client.async_get_device_identity.return_value = "other"

    with pytest.raises(PermissionError):
        await build_write_plan(
            client=client,
            expected_identity=IDENTITY,
            state_directory=tmp_path / "state",
            profile=WriteProfile.WRITE_SAFE,
        )

    client.async_get_config.assert_not_called()


async def test_identity_changes(
    client: MagicMock,
    tmp_path: Path,
) -> None:
    client.async_get_device_identity.side_effect = [
        IDENTITY,
        "other",
    ]

    with pytest.raises(PermissionError):
        await build_write_plan(
            client=client,
            expected_identity=IDENTITY,
            state_directory=tmp_path / "state",
            profile=WriteProfile.WRITE_SAFE,
        )


async def test_read_only_profile_rejected(
    client: MagicMock,
    tmp_path: Path,
) -> None:
    with pytest.raises(ValueError):
        await build_write_plan(
            client=client,
            expected_identity=IDENTITY,
            state_directory=tmp_path / "state",
            profile=WriteProfile.READ_ONLY,
        )
