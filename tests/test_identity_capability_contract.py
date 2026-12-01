"""Protect device identity and capability contracts over HTTP."""

import asyncio
from dataclasses import FrozenInstanceError

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from pironman import PironmanClient
from pironman.exceptions import PironmanAPIError


def create_device_app(metadata, network):
    """Create an independent simulated Pironman device."""

    async def metadata_handler(request):
        return web.json_response({"status": True, "data": metadata})

    async def network_handler(request):
        return web.json_response({"status": True, "data": network})

    app = web.Application()

    app.router.add_get(
        "/api/v1.0/get-device-info",
        metadata_handler,
    )

    app.router.add_get(
        "/api/v1.0/get-ips",
        network_handler,
    )

    return app


async def test_same_model_devices_remain_distinguishable():
    """Model recognition must not collapse independent identities."""

    app_a = create_device_app(
        {
            "id": "pironman5-max",
            "device_uid": "synthetic-device-a",
            "peripherals": ["oled", "storage"],
        },
        {"mac_eth0": "00:11:22:33:44:55"},
    )

    app_b = create_device_app(
        {
            "id": "pironman5-max",
            "device_uid": "synthetic-device-b",
            "peripherals": ["ws2812"],
        },
        {"mac_eth0": "00:11:22:33:44:66"},
    )

    async with (
        TestServer(app_a) as server_a,
        TestServer(app_b) as server_b,
        aiohttp.ClientSession() as session,
    ):
        client_a = PironmanClient(
            server_a.host,
            session,
            port=server_a.port,
        )

        client_b = PironmanClient(
            server_b.host,
            session,
            port=server_b.port,
        )

        for _ in range(5):
            info_a, info_b, mac_a, mac_b = await asyncio.gather(
                client_a.async_get_device_metadata(),
                client_b.async_get_device_metadata(),
                client_a.async_get_device_identity(),
                client_b.async_get_device_identity(),
            )

            assert info_a.model == info_b.model == "max"

            assert info_a.device_uid == "synthetic-device-a"
            assert info_b.device_uid == "synthetic-device-b"

            assert mac_a == "00:11:22:33:44:55"
            assert mac_b == "00:11:22:33:44:66"

            assert info_a.supports("oled") is True
            assert info_b.supports("oled") is False

            assert info_a.supports("ws2812") is False
            assert info_b.supports("ws2812") is True

        assert not session.closed


async def test_identity_change_at_existing_endpoint():
    """Expose changed identities without caching stale values."""

    network = {
        "mac_eth0": "00:11:22:33:44:55",
    }

    app = create_device_app(
        {"id": "pironman5-max"},
        network,
    )

    async with (
        TestServer(app) as server,
        aiohttp.ClientSession() as session,
    ):
        client = PironmanClient(
            server.host,
            session,
            port=server.port,
        )

        first = await client.async_get_device_identity()

        network["mac_eth0"] = "00:11:22:33:44:66"

        second = await client.async_get_device_identity()

        assert first == "00:11:22:33:44:55"
        assert second == "00:11:22:33:44:66"
        assert first != second


@pytest.mark.parametrize(
    "invalid_identity",
    [
        {},
        {"mac_eth0": None},
        {"mac_eth0": ""},
        {"mac_eth0": "invalid"},
        {"mac_eth0": "02:11:22:33:44:55"},
        {"mac_eth0": "01:11:22:33:44:55"},
        {"mac_eth0": "00:00:00:00:00:00"},
    ],
)
async def test_identity_loss_never_falls_back(invalid_identity):
    """Never silently substitute WLAN or virtual identities."""

    network = {
        "mac_eth0": "00:11:22:33:44:55",
        "mac_wlan0": "00:11:22:33:44:77",
        "mac_docker0": "00:11:22:33:44:88",
    }

    app = create_device_app(
        {"id": "pironman5-max"},
        network,
    )

    async with (
        TestServer(app) as server,
        aiohttp.ClientSession() as session,
    ):
        client = PironmanClient(
            server.host,
            session,
            port=server.port,
        )

        assert await client.async_get_device_identity() == ("00:11:22:33:44:55")

        network.pop("mac_eth0")
        network.update(invalid_identity)

        assert await client.async_get_device_identity() is None

        network["mac_eth0"] = "00:11:22:33:44:55"

        assert await client.async_get_device_identity() == ("00:11:22:33:44:55")


async def test_identity_endpoint_failure_and_recovery():
    """Keep transport failures distinct from missing identity."""

    calls = 0

    async def handler(request):
        nonlocal calls
        calls += 1

        if calls == 2:
            return web.Response(status=503)

        return web.json_response(
            {
                "status": True,
                "data": {
                    "mac_eth0": "00:11:22:33:44:55",
                },
            }
        )

    app = web.Application()

    app.router.add_get(
        "/api/v1.0/get-ips",
        handler,
    )

    async with (
        TestServer(app) as server,
        aiohttp.ClientSession() as session,
    ):
        client = PironmanClient(
            server.host,
            session,
            port=server.port,
        )

        assert await client.async_get_device_identity() == ("00:11:22:33:44:55")

        with pytest.raises(PironmanAPIError):
            await client.async_get_device_identity()

        assert await client.async_get_device_identity() == ("00:11:22:33:44:55")

        assert calls == 3
        assert not session.closed


@pytest.mark.parametrize(
    ("peripherals", "expected"),
    [
        (None, None),
        ("oled", None),
        ({"oled": True}, None),
        (["oled", None], None),
        (["oled", 123], None),
        (["oled", ""], None),
        ([], False),
        (["storage"], False),
        ([" OLED ", "oled"], True),
    ],
)
async def test_capability_contract_over_http(
    peripherals,
    expected,
):
    """Preserve unknown versus explicitly unsupported capabilities."""

    app = create_device_app(
        {
            "id": "pironman5-max",
            "peripherals": peripherals,
        },
        {},
    )

    async with (
        TestServer(app) as server,
        aiohttp.ClientSession() as session,
    ):
        client = PironmanClient(
            server.host,
            session,
            port=server.port,
        )

        info = await client.async_get_device_metadata()

        assert info.model == "max"
        assert info.supports("oled") is expected


async def test_metadata_snapshots_are_immutable():
    """Previously returned metadata must remain independent."""

    metadata = {
        "id": "pironman5-max",
        "device_uid": "synthetic-device-a",
        "peripherals": ["oled"],
    }

    app = create_device_app(
        metadata,
        {"mac_eth0": "00:11:22:33:44:55"},
    )

    async with (
        TestServer(app) as server,
        aiohttp.ClientSession() as session,
    ):
        client = PironmanClient(
            server.host,
            session,
            port=server.port,
        )

        first = await client.async_get_device_metadata()

        with pytest.raises(FrozenInstanceError):
            first.device_uid = "unexpected-change"

        metadata["device_uid"] = "synthetic-device-b"
        metadata["peripherals"] = ["storage"]

        second = await client.async_get_device_metadata()

        assert first.device_uid == "synthetic-device-a"
        assert second.device_uid == "synthetic-device-b"

        assert first.supports("oled") is True
        assert second.supports("oled") is False
        assert second.supports("storage") is True


async def test_vendor_uid_and_mac_remain_separate():
    """Do not conflate vendor UID and Ethernet identity."""

    metadata = {
        "id": "pironman5-max",
        "device_uid": "synthetic-vendor-uid",
    }

    network = {
        "mac_eth0": "00:11:22:33:44:55",
    }

    app = create_device_app(metadata, network)

    async with (
        TestServer(app) as server,
        aiohttp.ClientSession() as session,
    ):
        client = PironmanClient(
            server.host,
            session,
            port=server.port,
        )

        info = await client.async_get_device_metadata()
        identity = await client.async_get_device_identity()

        assert info.device_uid == "synthetic-vendor-uid"
        assert identity == "00:11:22:33:44:55"

        metadata.pop("device_uid")

        info = await client.async_get_device_metadata()

        assert info.device_uid is None
        assert not info.has_persistent_identity

        assert await client.async_get_device_identity() == ("00:11:22:33:44:55")
