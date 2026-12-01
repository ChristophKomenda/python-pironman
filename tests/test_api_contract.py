"""Protect the public SDK contract against vendor API changes."""

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from pironman import PironmanClient
from pironman.exceptions import PironmanAPIError


@pytest.mark.parametrize(
    "measurements",
    [
        {},
        {"cpu_temperature": 42.5},
        {
            "cpu_temperature": 42.5,
            "memory_usage": 0,
            "fan_running": False,
            "gpu_temperature": None,
        },
        {
            "future_metric": {
                "values": [0, False, None, 1.25],
                "nested": {"available": True},
            },
            "future_optional_field": None,
        },
        {
            "storage": {
                "/dev/nvme0n1": {"usage": 45.2},
                "/dev/sda": {"usage": 0},
            }
        },
    ],
)
async def test_measurement_payload_contract(measurements):
    """Preserve raw measurements from legacy and future APIs."""
    requests = []

    async def handler(request):
        requests.append(request.method)
        return web.json_response({"status": True, "data": measurements})

    app = web.Application()
    app.router.add_get("/api/v1.0/get-data", handler)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
            )

            result = await client.async_get_data()

            assert result == measurements
            assert type(result) is dict
            assert requests == ["GET"]
            assert not session.closed


async def test_zero_false_none_and_missing_are_distinct():
    """Do not normalize valid falsy measurements into missing values."""
    measurements = {
        "zero": 0,
        "disabled": False,
        "unavailable": None,
        "empty": "",
    }

    async def handler(request):
        return web.json_response({"status": True, "data": measurements})

    app = web.Application()
    app.router.add_get("/api/v1.0/get-data", handler)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
            )

            result = await client.async_get_data()

            assert type(result["zero"]) is int
            assert result["zero"] == 0
            assert result["disabled"] is False
            assert result["unavailable"] is None
            assert result["empty"] == ""
            assert "missing" not in result


@pytest.mark.parametrize(
    "metadata",
    [
        {},
        {"version": "1.3.20"},
        {"version": "1.3.21"},
        {
            "version": "future-version",
            "future_vendor_metadata": {"enabled": True},
        },
    ],
)
async def test_optional_metadata_backward_compatibility(metadata):
    """Optional metadata must not become a setup prerequisite."""

    async def handler(request):
        return web.json_response({"status": True, "data": metadata})

    app = web.Application()
    app.router.add_get("/api/v1.0/get-device-info", handler)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
            )

            raw = await client.async_get_device_info()
            info = await client.async_get_device_metadata()

            assert raw == metadata
            assert info.version == metadata.get("version")
            assert info.device_uid is None
            assert info.supports("oled") is None
            assert info.supports("ws2812") is None


@pytest.mark.parametrize(
    "status",
    [False, None, 0, 1, "true", "success", [], {}],
)
async def test_strict_api_success_contract(status):
    """Only the boolean true represents successful API status."""

    async def handler(request):
        return web.json_response({"status": status, "data": {}})

    app = web.Application()
    app.router.add_get("/api/v1.0/get-data", handler)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
            )

            with pytest.raises(PironmanAPIError):
                await client.async_get_data()


async def test_optional_capabilities_can_disappear_and_recover():
    """Read fresh capability metadata without retaining stale values."""
    payload = {
        "peripherals": ["oled", "ws2812"],
    }

    async def handler(request):
        return web.json_response({"status": True, "data": payload})

    app = web.Application()
    app.router.add_get("/api/v1.0/get-device-info", handler)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
            )

            first = await client.async_get_device_metadata()

            assert first.supports("oled") is True
            assert first.supports("ws2812") is True

            payload.clear()

            second = await client.async_get_device_metadata()

            assert second.supports("oled") is None
            assert second.supports("ws2812") is None

            payload["peripherals"] = ["oled"]

            third = await client.async_get_device_metadata()

            assert third.supports("oled") is True
            assert third.supports("ws2812") is False

            # Earlier metadata remains an independent snapshot.
            assert first.supports("ws2812") is True


async def test_read_operations_never_issue_writes():
    """Keep setup, identity lookup and polling read-only."""
    requests = []

    responses = {
        "get-device-info": {
            "id": "pironman5-max",
            "peripherals": ["oled"],
        },
        "get-data": {"cpu_temperature": 42.5},
        "get-config": {"oled_sleep_timeout": 10},
        "get-ips": {"mac_eth0": "00:11:22:33:44:55"},
    }

    async def handler(request):
        endpoint = request.match_info["endpoint"]
        requests.append((request.method, endpoint))

        assert request.method == "GET"
        assert endpoint in responses

        return web.json_response(
            {
                "status": True,
                "data": responses[endpoint],
            }
        )

    app = web.Application()
    app.router.add_route(
        "*",
        "/api/v1.0/{endpoint}",
        handler,
    )

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
            )

            await client.async_get_device_metadata()
            await client.async_get_data()
            await client.async_get_config()
            await client.async_get_ips()

            identity = await client.async_get_device_identity()

            assert identity == "00:11:22:33:44:55"

            assert requests == [
                ("GET", "get-device-info"),
                ("GET", "get-data"),
                ("GET", "get-config"),
                ("GET", "get-ips"),
                ("GET", "get-ips"),
            ]

            assert not session.closed
