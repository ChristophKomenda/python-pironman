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
