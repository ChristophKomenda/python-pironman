"""Validate the public typing contract of the installed SDK."""

from typing import Any, assert_type

import aiohttp

from pironman import (
    PironmanAPIInfo,
    PironmanClient,
    PironmanDeviceInfo,
    PironmanMeasurements,
    extract_device_identity,
    normalize_mac,
    numeric_measurement,
    power_measurements,
)


async def verify_client(session: aiohttp.ClientSession) -> None:
    """Check existing public client signatures without executing requests."""
    client = PironmanClient("192.0.2.1", session)

    assert_type(await client.async_get_device_info(), dict[str, Any])
    assert_type(await client.async_get_api_info(), PironmanAPIInfo)
    assert_type(await client.async_get_data(), dict[str, Any])
    assert_type(await client.async_get_config(), dict[str, Any])
    assert_type(await client.async_get_ips(), object)
    assert_type(await client.async_get_device_identity(), str | None)

    measurements = await client.async_get_measurements()

    assert_type(measurements, PironmanMeasurements)
    assert_type(measurements.numeric("cpu_temperature"), int | float | None)
    assert_type(measurements.boolean("fan_running"), bool | None)
    assert_type(measurements.text("status"), str | None)
    assert_type(measurements.contains("cpu_temperature"), bool)
    assert_type(measurements.raw(), dict[str, object])

    metadata = await client.async_get_device_metadata()

    assert_type(metadata, PironmanDeviceInfo)
    assert_type(metadata.model, str | None)
    assert_type(metadata.peripherals, frozenset[str] | None)
    assert_type(metadata.supports("oled"), bool | None)

    assert_type(await client.async_set_fan_mode(0), dict[str, Any])


def verify_helpers() -> None:
    """Check public identity and measurement helpers."""
    assert_type(normalize_mac("00:11:22:33:44:55"), str | None)
    assert_type(extract_device_identity({}), str | None)
    assert_type(numeric_measurement(42), int | float | None)
    assert_type(
        power_measurements({"battery_percentage": 42}, supported=True),
        dict[str, int | float | str],
    )
