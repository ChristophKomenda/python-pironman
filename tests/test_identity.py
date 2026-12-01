"""Tests for API-based Ethernet identity resolution."""

import aiohttp
import pytest

from pironman import (
    PironmanClient,
    extract_device_identity,
    normalize_mac,
)
from tests.http_mock import aioresponses


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("2C:CF:67:00:00:10", "2c:cf:67:00:00:10"),
        ("88-A2-9E-00-00-20", "88:a2:9e:00:00:20"),
        (" 2c:cf:67:00:00:10 ", "2c:cf:67:00:00:10"),
        ("00:00:00:00:00:00", None),
        ("ff:ff:ff:ff:ff:ff", None),
        ("01:00:5e:00:00:01", None),
        ("02:00:00:00:00:01", None),
        ("invalid", None),
        ("", None),
        (None, None),
        (123, None),
    ],
)
def test_normalize_mac(value, expected):
    """Validate and normalize MAC addresses."""
    assert normalize_mac(value) == expected


def test_ethernet_identity():
    """Prefer Ethernet independently of other interfaces."""
    data = {
        "mac_eth0": "2c:cf:67:00:00:10",
        "mac_wlan0": "2c:cf:67:00:00:11",
        "mac_docker0": "02:00:00:00:00:01",
    }

    assert extract_device_identity(data) == "2c:cf:67:00:00:10"


@pytest.mark.parametrize(
    "data",
    [
        {},
        None,
        [],
        "invalid",
        {"mac_wlan0": "2c:cf:67:00:00:11"},
        {"mac_docker0": "2c:cf:67:00:00:10"},
        {"mac_eth0": "invalid"},
    ],
)
def test_missing_identity(data):
    """Never invent an identity or switch interfaces."""
    assert extract_device_identity(data) is None


def test_ip_change():
    """Identity does not depend on the assigned IP."""
    before = {
        "ip_eth0": "192.0.2.10",
        "mac_eth0": "2c:cf:67:00:00:10",
    }

    after = {
        "ip_eth0": "192.0.2.20",
        "mac_eth0": "2c:cf:67:00:00:10",
    }

    assert extract_device_identity(before) == extract_device_identity(after)


def test_multiple_devices():
    """Different Ethernet MAC addresses distinguish devices."""
    first = {"mac_eth0": "2c:cf:67:00:00:10"}
    second = {"mac_eth0": "88:a2:9e:00:00:20"}

    assert extract_device_identity(first) != extract_device_identity(second)


def test_network_transition():
    """Keep the Ethernet identity during a WLAN transition."""
    before = {
        "ip_eth0": "192.0.2.10",
        "mac_eth0": "2c:cf:67:00:00:10",
    }

    after = {
        "ip_wlan0": "192.0.2.20",
        "mac_eth0": "2c:cf:67:00:00:10",
        "mac_wlan0": "2c:cf:67:00:00:11",
    }

    assert extract_device_identity(before) == extract_device_identity(after)


def test_changed_mac():
    """A changed configured MAC must not be hidden."""
    before = {"mac_eth0": "2c:cf:67:00:00:10"}
    after = {"mac_eth0": "88:a2:9e:00:00:20"}

    assert extract_device_identity(before) != extract_device_identity(after)


async def test_identity_api():
    """Retrieve identity using the existing vendor endpoint."""
    async with aiohttp.ClientSession() as session:
        client = PironmanClient("pironman.test", session)

        with aioresponses() as mocked:
            mocked.get(
                "http://pironman.test:34001/api/v1.0/get-ips",
                payload={
                    "status": True,
                    "data": {
                        "mac_eth0": "2c:cf:67:00:00:10",
                    },
                },
            )

            assert await client.async_get_device_identity() == (
                "2c:cf:67:00:00:10"
            )
