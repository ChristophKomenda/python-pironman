"""Regression tests for SDK transport and write trust boundaries."""

from unittest.mock import MagicMock

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer
from hypothesis import given, settings
from hypothesis import strategies as st

from pironman import PironmanClient
from pironman.exceptions import (
    PironmanAPIError,
    PironmanResponseError,
)

WRITE_ENDPOINTS = {
    "set-fan-mode",
    "set-fan-led",
    "set-rgb-enable",
    "set-rgb-color",
    "set-rgb-brightness",
    "set-rgb-style",
    "set-rgb-speed",
    "set-oled-enable",
    "set-oled-rotation",
    "set-oled-pages",
    "set-oled-sleep-timeout",
}


@settings(max_examples=200, derandomize=True, deadline=None)
@given(
    endpoint=st.text(max_size=128).filter(lambda value: value not in WRITE_ENDPOINTS)
)
async def test_unknown_write_endpoint_never_reaches_transport(endpoint):
    session = MagicMock(spec=aiohttp.ClientSession)
    client = PironmanClient("192.0.2.10", session)

    with pytest.raises(ValueError, match="Unsupported"):
        await client.async_post(endpoint, {})

    session.post.assert_not_called()


@settings(max_examples=200, derandomize=True, deadline=None)
@given(
    value=st.one_of(
        st.integers(max_value=-1),
        st.integers(min_value=101),
        st.booleans(),
        st.text(max_size=64),
        st.none(),
    )
)
async def test_invalid_brightness_never_reaches_transport(value):
    session = MagicMock(spec=aiohttp.ClientSession)
    client = PironmanClient("192.0.2.10", session)

    with pytest.raises(ValueError):
        await client.async_set_rgb_brightness(value)

    session.post.assert_not_called()


@pytest.mark.parametrize("method", ["GET", "POST"])
@pytest.mark.parametrize("status", [301, 302, 307, 308])
async def test_redirect_is_never_followed(method, status):
    requests = []

    async def redirect(request):
        return web.Response(
            status=status,
            headers={"Location": "/unexpected"},
        )

    async def unexpected(request):
        requests.append(request.method)

        return web.json_response({"status": True, "data": {}})

    app = web.Application()

    app.router.add_get(
        "/api/v1.0/get-data",
        redirect,
    )

    app.router.add_post(
        "/api/v1.0/set-rgb-brightness",
        redirect,
    )

    app.router.add_route("*", "/unexpected", unexpected)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
            )

            with pytest.raises(PironmanAPIError):
                if method == "GET":
                    await client.async_get_data()
                else:
                    await client.async_set_rgb_brightness(50)

            assert requests == []
            assert not session.closed


@pytest.mark.parametrize(
    "status_value",
    [1, "true", [], {}, None, False],
)
async def test_api_status_must_be_boolean_true(status_value):
    async def handler(request):
        return web.json_response(
            {
                "status": status_value,
                "data": {"cpu_temperature": 42},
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


@pytest.mark.parametrize(
    "body",
    [
        "{",
        "[",
        '{"status": true',
        "not-json",
    ],
)
async def test_malformed_json_is_rejected(body):
    async def handler(request):
        return web.Response(
            text=body,
            content_type="application/json",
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

            with pytest.raises(
                PironmanResponseError,
                match="invalid JSON",
            ):
                await client.async_get_data()
