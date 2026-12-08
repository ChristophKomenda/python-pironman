"""Experimental SDK-backed transactional write execution."""

from pathlib import Path
from typing import cast

from conformance.device_lock import device_lock
from conformance.hardware_profiles import resolve_hardware_profile
from conformance.write_adapter import HardwareAdapter
from conformance.write_contracts import validate_write_value
from conformance.write_policy import WriteAuthorization
from conformance.write_transaction import (
    RecoveryJournal,
    Setting,
    TransactionResult,
    execute_transaction,
    same_setting,
)
from pironman import PironmanClient


async def _dispatch(
    adapter: HardwareAdapter,
    value: Setting,
) -> None:
    """Dispatch an already authorized setting via typed SDK methods."""
    endpoint = adapter.binding.endpoint
    client = adapter.client

    validate_write_value(endpoint, value)

    await adapter.verify_device()

    if endpoint == "set-fan-mode":
        current = await adapter.read()

        if not same_setting(current, value):
            raise PermissionError("Fan mode changes are prohibited")

        await client.async_set_fan_mode(cast(int, value))

    elif endpoint == "set-fan-led":
        await client.async_set_fan_led(cast(str, value))

    elif endpoint == "set-rgb-enable":
        await client.async_set_rgb_enabled(cast(bool, value))

    elif endpoint == "set-rgb-color":
        await client.async_set_rgb_color(cast(str, value))

    elif endpoint == "set-rgb-brightness":
        await client.async_set_rgb_brightness(cast(int, value))

    elif endpoint == "set-rgb-style":
        await client.async_set_rgb_style(cast(str, value))

    elif endpoint == "set-rgb-speed":
        await client.async_set_rgb_speed(cast(int, value))

    elif endpoint == "set-oled-enable":
        await client.async_set_oled_enabled(cast(bool, value))

    elif endpoint == "set-oled-rotation":
        await client.async_set_oled_rotation(cast(int, value))

    elif endpoint == "set-oled-pages":
        await client.async_set_oled_pages(list(cast(list[str], value)))

    elif endpoint == "set-oled-sleep-timeout":
        await client.async_set_oled_sleep_timeout(cast(int, value))

    else:
        raise ValueError("Unsupported write endpoint")


async def execute_hardware_transaction(
    *,
    client: PironmanClient,
    expected_identity: str,
    endpoint: str,
    target: Setting,
    state_directory: Path,
    authorization: WriteAuthorization,
    exclusive_access_confirmed: bool = False,
    synchronous_vendor_writes_confirmed: bool = False,
) -> TransactionResult:
    """Experimental execution interface for controlled validation.

    External exclusivity and synchronous vendor completion are
    caller prerequisites. They are not established by this module.

    No CLI or automatic hardware execution is enabled.
    """
    if exclusive_access_confirmed is not True:
        raise PermissionError("Exclusive external device access required")

    if synchronous_vendor_writes_confirmed is not True:
        raise PermissionError("Vendor write completion contract unverified")

    validate_write_value(endpoint, target)

    if isinstance(target, list):
        target = list(target)

    with device_lock(
        state_directory,
        expected_identity,
    ) as journal_path:
        if journal_path.exists() or journal_path.is_symlink():
            raise PermissionError("Unresolved device recovery journal")

        identity = await client.async_get_device_identity()

        if identity != expected_identity:
            raise PermissionError("Device identity mismatch")

        metadata = await client.async_get_device_metadata()

        profile = resolve_hardware_profile(metadata)

        binding = profile.get_binding(
            endpoint,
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

        async def guarded_write(value: Setting) -> None:
            await _dispatch(adapter, value)

        return await execute_transaction(
            device_id=expected_identity,
            endpoint=endpoint,
            target=target,
            read=adapter.read,
            write=guarded_write,
            authorization=authorization,
            capability_confirmed=True,
            journal=RecoveryJournal(journal_path),
        )
