"""Read-only live conformance tests for the Pironman REST API."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Never

import aiohttp
import pytest

from pironman import PironmanClient, normalize_mac
from pironman.exceptions import PironmanAPIError

from .conftest import LiveOptions
from .contracts import validate_payload


@asynccontextmanager
async def connect(options: LiveOptions) -> AsyncIterator[PironmanClient]:
    """Create an independent SDK client."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient(
            options["host"],
            session,
            port=options["port"],
            timeout=options["timeout"],
        )

        yield client

        assert not session.closed


def optional_unavailable(options: LiveOptions, message: str) -> Never:
    """Handle optional metadata according to the test profile."""
    if options["strict"]:
        pytest.fail(message)

    pytest.skip(message)


async def read_network(client: PironmanClient, options: LiveOptions) -> object:
    """Read optional network metadata."""
    try:
        return await client.async_get_ips()

    except PironmanAPIError as error:
        # Only explicitly unavailable endpoints are optional.
        # Server failures and unexpected API errors must fail.
        if str(error).endswith(("HTTP 404", "HTTP 405", "HTTP 501")):
            optional_unavailable(
                options,
                "Optional network endpoint unavailable",
            )

        raise


async def test_device_info_contract(live_options: LiveOptions) -> None:
    """Require a successful device metadata object."""
    async with connect(live_options) as client:
        info = await client.async_get_device_info()

        assert isinstance(info, dict)
        assert info, "Device metadata must not be empty"
        assert not validate_payload(
            "get-device-info",
            info,
            strict=live_options["strict"],
        )


async def test_typed_metadata_contract(live_options: LiveOptions) -> None:
    """Validate metadata consumed by Python integrations."""
    async with connect(live_options) as client:
        info = await client.async_get_device_metadata()

        assert info.name is None or isinstance(info.name, str)

        assert info.version is None or isinstance(info.version, str)

        assert info.model_id is None or isinstance(info.model_id, str)

        if live_options["strict"]:
            assert info.version, "Missing software version"


async def test_model_recognition(live_options: LiveOptions) -> None:
    """Check normalized model recognition."""
    async with connect(live_options) as client:
        info = await client.async_get_device_metadata()

        expected = live_options["model"]

        if expected is not None:
            assert info.model == expected

        elif info.model is None:
            optional_unavailable(
                live_options,
                "Model is not recognized by the SDK",
            )

        else:
            assert info.model in {
                "base",
                "mini",
                "max",
                "pro_max",
                "ultra",
            }


async def test_measurement_contract(live_options: LiveOptions) -> None:
    """Require a successful measurement object."""
    async with connect(live_options) as client:
        measurements = await client.async_get_data()

        assert isinstance(measurements, dict)
        assert measurements, "Measurement object is empty"
        assert not validate_payload(
            "get-data",
            measurements,
            strict=live_options["strict"],
        )


async def test_configuration_contract(live_options: LiveOptions) -> None:
    """Read configuration without changing hardware."""
    async with connect(live_options) as client:
        configuration = await client.async_get_config()

        assert isinstance(configuration, dict)
        assert not validate_payload(
            "get-config",
            configuration,
        )


async def test_capability_metadata(live_options: LiveOptions) -> None:
    """Validate explicit capability metadata when available."""
    async with connect(live_options) as client:
        raw = await client.async_get_device_info()
        info = await client.async_get_device_metadata()

        peripherals = raw.get("peripherals")

        if peripherals is None:
            optional_unavailable(
                live_options,
                "Optional peripheral metadata unavailable",
            )

        assert isinstance(peripherals, list)

        assert all(isinstance(item, str) and item.strip() for item in peripherals)

        assert info.peripherals == frozenset(
            item.strip().casefold() for item in peripherals
        )


async def test_capability_semantics(live_options: LiveOptions) -> None:
    """Distinguish unknown from explicitly absent capabilities."""
    async with connect(live_options) as client:
        info = await client.async_get_device_metadata()

        for capability in ("oled", "ws2812", "storage"):
            supported = info.supports(capability)

            if info.peripherals is None:
                assert supported is None
            else:
                assert supported is (capability in info.peripherals)


async def test_optional_network_endpoint(live_options: LiveOptions) -> None:
    """Verify the optional network endpoint is readable."""
    async with connect(live_options) as client:
        await read_network(client, live_options)


async def test_ethernet_identity_contract(live_options: LiveOptions) -> None:
    """Validate normalized Ethernet identity candidates."""
    async with connect(live_options) as client:
        network = await read_network(
            client,
            live_options,
        )

        if not isinstance(network, dict):
            optional_unavailable(
                live_options,
                "Network metadata is not an identity object",
            )

        expected = normalize_mac(network.get("mac_eth0"))

        identity = await client.async_get_device_identity()

        # Avoid displaying actual MAC addresses on failure.
        if identity != expected:
            pytest.fail("Ethernet identity differs from normalized metadata")

        if identity is None:
            optional_unavailable(
                live_options,
                "No valid Ethernet identity candidate",
            )


async def test_identity_repeatability(live_options: LiveOptions) -> None:
    """Require identity consistency during repeated requests."""
    async with connect(live_options) as client:
        await read_network(client, live_options)

        first = await client.async_get_device_identity()

        if first is None:
            optional_unavailable(
                live_options,
                "No valid Ethernet identity candidate",
            )

        for _ in range(3):
            current = await client.async_get_device_identity()

            if current != first:
                pytest.fail("Ethernet identity changed during validation")


async def test_metadata_repeatability(live_options: LiveOptions) -> None:
    """Validate stable model metadata across repeated requests."""
    async with connect(live_options) as client:
        first = await client.async_get_device_metadata()

        for _ in range(3):
            current = await client.async_get_device_metadata()

            assert current.model == first.model
            assert current.version == first.version
            assert current.peripherals == first.peripherals


async def test_repeated_measurement_reads(live_options: LiveOptions) -> None:
    """Check that the API tolerates repeated read-only polling."""
    async with connect(live_options) as client:
        for _ in range(5):
            data = await client.async_get_data()

            assert isinstance(data, dict)
            assert data

            await asyncio.sleep(0.1)


async def test_concurrent_reads(live_options: LiveOptions) -> None:
    """Exercise concurrent read-only SDK operations."""
    async with connect(live_options) as client:
        metadata, measurements, configuration = await asyncio.gather(
            client.async_get_device_info(),
            client.async_get_data(),
            client.async_get_config(),
        )

        assert isinstance(metadata, dict)
        assert isinstance(measurements, dict)
        assert isinstance(configuration, dict)
