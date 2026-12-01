"""Protect async reliability and recovery contracts."""

import asyncio

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from pironman import PironmanClient
from pironman.exceptions import (
    PironmanAPIError,
    PironmanTimeoutError,
)


async def test_recovery_after_temporary_api_failure():
    """Recover using the same client and HTTP session."""
    calls = 0

    async def handler(request):
        nonlocal calls
        calls += 1

        if calls == 1:
            return web.Response(status=503)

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

            with pytest.raises(PironmanAPIError):
                await client.async_get_data()

            assert not session.closed
            assert calls == 1

            result = await client.async_get_data()

            assert result == {"cpu_temperature": 42.5}
            assert calls == 2
            assert not session.closed


async def test_repeated_concurrent_reads():
    """Concurrent requests must not corrupt response data."""
    calls = 0

    async def handler(request):
        nonlocal calls
        calls += 1
        sequence = calls

        await asyncio.sleep(0)

        return web.json_response(
            {
                "status": True,
                "data": {"sequence": sequence},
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

            results = await asyncio.gather(
                *(client.async_get_data() for _ in range(20))
            )

            assert calls == 20
            assert sorted(result["sequence"] for result in results) == list(
                range(1, 21)
            )

            assert not session.closed


async def test_concurrent_device_isolation():
    """Two clients may safely share an external HTTP session."""

    def create_app(device_name, temperature):
        async def handler(request):
            return web.json_response(
                {
                    "status": True,
                    "data": {
                        "device": device_name,
                        "cpu_temperature": temperature,
                    },
                }
            )

        app = web.Application()
        app.router.add_get("/api/v1.0/get-data", handler)
        return app

    app_a = create_app("device-a", 42.5)
    app_b = create_app("device-b", 51.0)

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

        results = await asyncio.gather(
            *(client.async_get_data() for client in (client_a, client_b) * 10)
        )

        for index, result in enumerate(results):
            expected = (
                {
                    "device": "device-a",
                    "cpu_temperature": 42.5,
                }
                if index % 2 == 0
                else {
                    "device": "device-b",
                    "cpu_temperature": 51.0,
                }
            )

            assert result == expected

        assert not session.closed


async def test_failed_device_does_not_affect_other_device():
    """An API failure must remain isolated to its own client."""

    async def failed_handler(request):
        return web.Response(status=503)

    async def healthy_handler(request):
        return web.json_response(
            {
                "status": True,
                "data": {"cpu_temperature": 45.0},
            }
        )

    failed_app = web.Application()
    failed_app.router.add_get(
        "/api/v1.0/get-data",
        failed_handler,
    )

    healthy_app = web.Application()
    healthy_app.router.add_get(
        "/api/v1.0/get-data",
        healthy_handler,
    )

    async with (
        TestServer(failed_app) as failed_server,
        TestServer(healthy_app) as healthy_server,
        aiohttp.ClientSession() as session,
    ):
        failed_client = PironmanClient(
            failed_server.host,
            session,
            port=failed_server.port,
        )

        healthy_client = PironmanClient(
            healthy_server.host,
            session,
            port=healthy_server.port,
        )

        failed, healthy = await asyncio.gather(
            failed_client.async_get_data(),
            healthy_client.async_get_data(),
            return_exceptions=True,
        )

        assert isinstance(failed, PironmanAPIError)
        assert healthy == {"cpu_temperature": 45.0}

        assert not session.closed

        assert await healthy_client.async_get_data() == {
            "cpu_temperature": 45.0,
        }


async def test_request_cancellation_and_recovery():
    """Cancellation must propagate and preserve session usability."""
    started = asyncio.Event()
    release = asyncio.Event()
    calls = 0

    async def handler(request):
        nonlocal calls
        calls += 1

        if calls == 1:
            started.set()
            await release.wait()

        return web.json_response(
            {
                "status": True,
                "data": {"available": True},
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
                timeout=10,
            )

            task = asyncio.create_task(client.async_get_data())

            try:
                await asyncio.wait_for(
                    started.wait(),
                    timeout=5,
                )

                task.cancel()

                with pytest.raises(asyncio.CancelledError):
                    await task

                assert task.cancelled()
                assert not session.closed

            finally:
                release.set()

                if not task.done():
                    task.cancel()
                    await asyncio.gather(
                        task,
                        return_exceptions=True,
                    )

            result = await client.async_get_data()

            assert result == {"available": True}
            assert calls == 2
            assert not session.closed


async def test_read_timeout_and_recovery():
    """A timed-out request must not permanently break the client."""
    release = asyncio.Event()
    calls = 0

    async def handler(request):
        nonlocal calls
        calls += 1

        if calls == 1:
            await release.wait()

        return web.json_response(
            {
                "status": True,
                "data": {"available": True},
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
                timeout=0.5,
            )

            try:
                with pytest.raises(PironmanTimeoutError):
                    await client.async_get_data()

                assert calls == 1
                assert not session.closed

            finally:
                release.set()

            assert await client.async_get_data() == {
                "available": True,
            }

            assert calls == 2


async def test_write_timeout_never_retries():
    """Never automatically repeat an ambiguous hardware write."""
    release = asyncio.Event()
    payloads = []

    async def handler(request):
        payloads.append(await request.json())
        await release.wait()

        return web.json_response({"status": True})

    app = web.Application()
    app.router.add_post(
        "/api/v1.0/set-rgb-brightness",
        handler,
    )

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
                timeout=0.5,
            )

            try:
                with pytest.raises(PironmanTimeoutError):
                    await client.async_set_rgb_brightness(50)

                assert payloads == [{"brightness": 50}]
                assert not session.closed

            finally:
                release.set()


@pytest.mark.parametrize("status", [307, 308])
async def test_write_redirect_is_not_followed(status):
    """Hardware writes must never follow HTTP redirects."""
    original_calls = 0
    redirected_calls = 0

    async def original_handler(request):
        nonlocal original_calls
        original_calls += 1

        return web.Response(
            status=status,
            headers={"Location": "/unexpected-target"},
        )

    async def redirected_handler(request):
        nonlocal redirected_calls
        redirected_calls += 1

        return web.json_response({"status": True})

    app = web.Application()

    app.router.add_post(
        "/api/v1.0/set-rgb-brightness",
        original_handler,
    )

    app.router.add_post(
        "/unexpected-target",
        redirected_handler,
    )

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
            )

            with pytest.raises(PironmanAPIError):
                await client.async_set_rgb_brightness(50)

            assert original_calls == 1
            assert redirected_calls == 0
            assert not session.closed
