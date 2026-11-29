"""Tests for Pironman write operations."""

from unittest.mock import MagicMock, patch

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from pironman import (
    PironmanAPIError,
    PironmanClient,
    PironmanConnectionError,
    PironmanResponseError,
    PironmanTimeoutError,
)


@pytest.mark.parametrize(
    ("method", "value", "endpoint", "payload"),
    [
        ("async_set_fan_mode", 3, "set-fan-mode", {"fan_mode": 3}),
        ("async_set_fan_led", "follow", "set-fan-led", {"led": "follow"}),
        ("async_set_rgb_enabled", True, "set-rgb-enable", {"enable": True}),
        ("async_set_rgb_color", "#AABBCC", "set-rgb-color", {"color": "#aabbcc"}),
        ("async_set_rgb_brightness", 50, "set-rgb-brightness", {"brightness": 50}),
        ("async_set_rgb_style", "solid", "set-rgb-style", {"style": "solid"}),
        ("async_set_rgb_speed", 50, "set-rgb-speed", {"speed": 50}),
        ("async_set_oled_enabled", True, "set-oled-enable", {"enable": True}),
        ("async_set_oled_rotation", 180, "set-oled-rotation", {"rotation": 180}),
        ("async_set_oled_pages", ["mix"], "set-oled-pages", {"pages": ["mix"]}),
        ("async_set_oled_sleep_timeout", 10, "set-oled-sleep-timeout", {"timeout": 10}),
    ],
)
async def test_write_operation(method, value, endpoint, payload):
    """Verify actual HTTP method, endpoint and JSON payload."""

    async def handler(request):
        assert request.method == "POST"
        assert await request.json() == payload
        return web.json_response({"status": True})

    app = web.Application()
    app.router.add_post(f"/api/v1.0/{endpoint}", handler)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(server.host, session, port=server.port)

            result = await getattr(client, method)(value)

            assert result == {"status": True}
            assert not session.closed


@pytest.mark.parametrize(
    ("method", "value"),
    [
        ("async_set_fan_mode", -1),
        ("async_set_fan_mode", 5),
        ("async_set_fan_mode", True),
        ("async_set_fan_led", "invalid"),
        ("async_set_rgb_enabled", 1),
        ("async_set_rgb_color", "red"),
        ("async_set_rgb_color", "#gggggg"),
        ("async_set_rgb_color", 123),
        ("async_set_rgb_brightness", -1),
        ("async_set_rgb_brightness", 101),
        ("async_set_rgb_brightness", True),
        ("async_set_rgb_style", "invalid"),
        ("async_set_rgb_speed", 101),
        ("async_set_rgb_speed", -1),
        ("async_set_oled_enabled", 1),
        ("async_set_oled_rotation", 90),
        ("async_set_oled_pages", []),
        ("async_set_oled_pages", ["invalid"]),
        ("async_set_oled_pages", "mix"),
        ("async_set_oled_sleep_timeout", -1),
        ("async_set_oled_sleep_timeout", True),
    ],
)
async def test_invalid_write_input(method, value):
    """Reject invalid inputs before sending a request."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient("pironman.test", session)

        with patch.object(session, "post") as post:
            with pytest.raises(ValueError):
                await getattr(client, method)(value)

            post.assert_not_called()


async def test_unknown_endpoint():
    """Reject endpoints outside the supported allowlist."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient("pironman.test", session)

        with patch.object(session, "post") as post:
            with pytest.raises(ValueError):
                await client.async_post("../invalid", {})

            post.assert_not_called()


@pytest.mark.parametrize(
    ("status", "payload", "error"),
    [
        (404, {"status": False}, PironmanAPIError),
        (500, {"status": False}, PironmanAPIError),
        (200, {"status": False}, PironmanAPIError),
        (200, [], PironmanResponseError),
        (200, None, PironmanResponseError),
    ],
)
async def test_write_errors(status, payload, error):
    """Handle unsuccessful or malformed API responses."""

    async def handler(request):
        return web.json_response(payload, status=status)

    app = web.Application()
    app.router.add_post("/api/v1.0/set-rgb-enable", handler)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(server.host, session, port=server.port)

            with pytest.raises(error):
                await client.async_set_rgb_enabled(True)


async def test_invalid_write_json():
    """Reject malformed JSON."""

    async def handler(request):
        return web.Response(text="invalid JSON")

    app = web.Application()
    app.router.add_post("/api/v1.0/set-rgb-enable", handler)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(server.host, session, port=server.port)

            with pytest.raises(PironmanResponseError):
                await client.async_set_rgb_enabled(True)


@pytest.mark.parametrize(
    ("exception", "expected"),
    [
        (TimeoutError(), PironmanTimeoutError),
        (aiohttp.ClientConnectionError(), PironmanConnectionError),
    ],
)
async def test_write_transport_error(exception, expected):
    """Handle transport failures without retrying writes."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient("pironman.test", session)

        context = MagicMock()
        context.__aenter__.side_effect = exception

        with patch.object(session, "post", return_value=context) as post:
            with pytest.raises(expected):
                await client.async_set_rgb_enabled(True)

            post.assert_called_once()
