"""Tests for the asynchronous Pironman REST client."""

import aiohttp
import pytest

from pironman import (
    PironmanAPIError,
    PironmanClient,
    PironmanConnectionError,
    PironmanResponseError,
    PironmanTimeoutError,
)
from tests.http_mock import aioresponses

HOST = "pironman.test"
BASE = f"http://{HOST}:34001/api/v1.0"


@pytest.mark.parametrize(
    ("endpoint", "method", "data"),
    [
        (
            "get-device-info",
            "async_get_device_info",
            {"name": "Pironman 5 Max", "version": "1.3.20"},
        ),
        (
            "get-data",
            "async_get_data",
            {"cpu_temperature": 42.5},
        ),
        (
            "get-config",
            "async_get_config",
            {"system": {"oled_sleep_timeout": 10}},
        ),
        (
            "get-ips",
            "async_get_ips",
            {"eth0": "192.0.2.10"},
        ),
        (
            "get-ips",
            "async_get_ips",
            [{"interface": "eth0", "ip": "192.0.2.10"}],
        ),
    ],
)
async def test_successful_request(endpoint, method, data):
    """Return data from each supported endpoint."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient(HOST, session)

        with aioresponses() as mocked:
            mocked.get(
                f"{BASE}/{endpoint}",
                payload={"status": True, "data": data},
            )
            assert await getattr(client, method)() == data

        assert not session.closed


@pytest.mark.parametrize("status", [301, 404, 500, 503])
async def test_http_error(status):
    """Reject unsuccessful HTTP responses."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient(HOST, session)

        with aioresponses() as mocked:
            mocked.get(f"{BASE}/get-data", status=status)

            with pytest.raises(PironmanAPIError):
                await client.async_get_data()


async def test_api_error():
    """Reject unsuccessful API status."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient(HOST, session)

        with aioresponses() as mocked:
            mocked.get(
                f"{BASE}/get-data",
                payload={"status": False},
            )

            with pytest.raises(PironmanAPIError):
                await client.async_get_data()


@pytest.mark.parametrize(
    "payload",
    [
        [],
        {"status": True},
        {"status": True, "data": []},
        {"status": True, "data": None},
        {"status": True, "data": "invalid"},
    ],
)
async def test_invalid_response(payload):
    """Reject invalid response structures."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient(HOST, session)

        with aioresponses() as mocked:
            mocked.get(
                f"{BASE}/get-data",
                payload=payload,
            )

            with pytest.raises(PironmanResponseError):
                await client.async_get_data()


@pytest.mark.parametrize("body", ["{invalid", "null"])
async def test_invalid_json(body):
    """Reject malformed or invalid JSON responses."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient(HOST, session)

        with aioresponses() as mocked:
            mocked.get(
                f"{BASE}/get-data",
                body=body,
                content_type="application/json",
            )

            with pytest.raises(PironmanResponseError):
                await client.async_get_data()


async def test_connection_error():
    """Translate connection failures."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient(HOST, session)

        with aioresponses() as mocked:
            mocked.get(
                f"{BASE}/get-data",
                exception=aiohttp.ClientConnectionError(),
            )

            with pytest.raises(PironmanConnectionError):
                await client.async_get_data()


async def test_timeout():
    """Translate request timeouts."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient(HOST, session)

        with aioresponses() as mocked:
            mocked.get(
                f"{BASE}/get-data",
                exception=TimeoutError(),
            )

            with pytest.raises(PironmanTimeoutError):
                await client.async_get_data()


async def test_optional_endpoint_unavailable():
    """Expose optional endpoint failures."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient(HOST, session)

        with aioresponses() as mocked:
            mocked.get(f"{BASE}/get-ips", status=404)

            with pytest.raises(PironmanAPIError):
                await client.async_get_ips()


async def test_custom_port():
    """Support non-default ports."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient(HOST, session, port=8080)

        with aioresponses() as mocked:
            mocked.get(
                f"http://{HOST}:8080/api/v1.0/get-data",
                payload={"status": True, "data": {}},
            )

            assert await client.async_get_data() == {}


async def test_ipv6():
    """Support IPv6 addresses."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient("::1", session)

        with aioresponses() as mocked:
            mocked.get(
                "http://[::1]:34001/api/v1.0/get-data",
                payload={"status": True, "data": {}},
            )

            assert await client.async_get_data() == {}


@pytest.mark.parametrize(
    "host",
    ["", "http://example.test", "host/path", "host?query", "a b"],
)
async def test_invalid_host(host):
    """Reject invalid host inputs."""
    async with aiohttp.ClientSession() as session:
        with pytest.raises(ValueError):
            PironmanClient(host, session)


@pytest.mark.parametrize("port", [0, -1, 65536, True, False, 34001.5])
async def test_invalid_port(port):
    """Reject invalid TCP ports."""
    async with aiohttp.ClientSession() as session:
        with pytest.raises(ValueError):
            PironmanClient(HOST, session, port=port)


@pytest.mark.parametrize(
    "timeout", [0, -1, True, False, float("nan"), float("inf"), float("-inf")]
)
async def test_invalid_timeout(timeout):
    """Reject invalid and non-finite timeouts."""
    async with aiohttp.ClientSession() as session:
        with pytest.raises(ValueError):
            PironmanClient(HOST, session, timeout=timeout)


async def test_bracketed_ipv6():
    """Accept an explicitly bracketed IPv6 host."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient("[::1]", session)

        with aioresponses() as mocked:
            mocked.get(
                "http://[::1]:34001/api/v1.0/get-data",
                payload={"status": True, "data": {}},
            )

            assert await client.async_get_data() == {}
