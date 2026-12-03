"""Protect typed telemetry snapshots and raw API compatibility."""

import aiohttp
import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from pironman import PironmanClient, PironmanMeasurements


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0, 0),
        (42, 42),
        (42.5, 42.5),
        (-1, -1),
        (10**400, 10**400),
        (True, None),
        (False, None),
        (None, None),
        ("42", None),
        (float("nan"), None),
        (float("inf"), None),
        ({}, None),
        ([], None),
    ],
)
def test_numeric_measurement(value, expected):
    snapshot = PironmanMeasurements({"metric": value})

    assert snapshot.numeric("metric") == expected


@pytest.mark.parametrize("value", [True, False])
def test_boolean_measurement(value):
    snapshot = PironmanMeasurements({"metric": value})

    assert snapshot.boolean("metric") is value


@pytest.mark.parametrize("value", [0, 1, None, "true", {}, []])
def test_invalid_boolean_measurement(value):
    snapshot = PironmanMeasurements({"metric": value})

    assert snapshot.boolean("metric") is None


@pytest.mark.parametrize("value", ["", "active", "unknown"])
def test_text_measurement(value):
    snapshot = PironmanMeasurements({"metric": value})

    assert snapshot.text("metric") == value


@pytest.mark.parametrize("value", [None, 42, False, {}, []])
def test_invalid_text_measurement(value):
    snapshot = PironmanMeasurements({"metric": value})

    assert snapshot.text("metric") is None


def test_missing_and_null_fields():
    snapshot = PironmanMeasurements({"unavailable": None})

    assert snapshot.contains("unavailable")
    assert not snapshot.contains("missing")

    assert snapshot.numeric("missing") is None
    assert snapshot.boolean("missing") is None
    assert snapshot.text("missing") is None


def test_independent_nested_snapshot():
    payload = {
        "cpu_temperature": 42.5,
        "future_metric": {"values": [0, False, None]},
    }

    snapshot = PironmanMeasurements(payload)

    payload["cpu_temperature"] = 99
    payload["future_metric"]["values"].append(100)

    assert snapshot.numeric("cpu_temperature") == 42.5

    expected = {
        "cpu_temperature": 42.5,
        "future_metric": {"values": [0, False, None]},
    }

    assert snapshot.raw() == expected

    copy = snapshot.raw()
    copy["cpu_temperature"] = 100

    assert snapshot.raw() == expected


def test_empty_snapshot():
    snapshot = PironmanMeasurements({})

    assert snapshot.raw() == {}
    assert not snapshot.contains("missing")


async def test_typed_measurements_over_http():
    requests = []

    payload = {
        "cpu_temperature": 42.5,
        "cpu_percent": 0,
        "fan_running": False,
        "future_metric": {"values": [0, None]},
    }

    async def handler(request):
        requests.append(request.method)

        return web.json_response({"status": True, "data": payload})

    app = web.Application()
    app.router.add_get("/api/v1.0/get-data", handler)

    async with TestServer(app) as server:
        async with aiohttp.ClientSession() as session:
            client = PironmanClient(
                server.host,
                session,
                port=server.port,
            )

            snapshot = await client.async_get_measurements()

            assert isinstance(snapshot, PironmanMeasurements)
            assert snapshot.numeric("cpu_temperature") == 42.5
            assert snapshot.numeric("cpu_percent") == 0
            assert snapshot.boolean("fan_running") is False
            assert snapshot.raw() == payload

            raw = await client.async_get_data()

            assert type(raw) is dict
            assert raw == payload

            assert requests == ["GET", "GET"]
            assert not session.closed
