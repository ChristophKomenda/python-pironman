"""Exercise the client against a real local HTTP server."""

import aiohttp
from aiohttp import web
from aiohttp.test_utils import TestServer

from pironman import PironmanClient


async def test_real_http_transport():
    """Verify real HTTP communication without mocking aiohttp."""

    async def handler(request):
        return web.json_response(
            {
                "status": True,
                "data": {"cpu_temperature": 42.5},
            }
        )

    app = web.Application()
    app.router.add_get("/api/v1.0/get-data", handler)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
            )

            assert await client.async_get_data() == {"cpu_temperature": 42.5}

            assert not session.closed


async def test_real_device_metadata():
    """Parse typed metadata through a real HTTP connection."""

    async def handler(request):
        return web.json_response(
            {
                "status": True,
                "data": {
                    "id": "pironman5-max",
                    "name": "Pironman 5 Max",
                    "version": "1.3.21",
                    "peripherals": ["oled", "rgb"],
                },
            }
        )

    app = web.Application()
    app.router.add_get("/api/v1.0/get-device-info", handler)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
            )

            info = await client.async_get_device_metadata()

            assert info.model == "max"
            assert info.version == "1.3.21"
            assert info.device_uid is None
            assert info.supports("oled") is True
            assert not session.closed
