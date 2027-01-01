"""Validate SDK mappings without accessing physical devices."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from conformance.inventory import ENDPOINTS, PREVIEW_WRITE_ENDPOINTS
from conformance.write_adapter import (
    SDK_METHODS,
    EndpointBinding,
    HardwareAdapter,
    extract_setting,
)
from pironman import PironmanClient
from pironman.device import PironmanDeviceInfo

IDENTITY = "00:11:22:33:44:55"

BINDING = EndpointBinding(
    endpoint="set-rgb-brightness",
    config_path=("config", "rgb", "brightness"),
    peripheral="ws2812",
)


@pytest.fixture
def client() -> MagicMock:
    device = MagicMock(spec=PironmanClient)

    device.async_get_device_identity = AsyncMock(return_value=IDENTITY)

    device.async_get_device_metadata = AsyncMock(
        return_value=PironmanDeviceInfo(
            name="Pironman",
            model="max",
            model_id=None,
            version="1.3.21",
            device_uid=None,
            peripherals=frozenset({"ws2812"}),
        )
    )

    device.async_get_config = AsyncMock(
        return_value={
            "config": {
                "rgb": {"brightness": 25},
            }
        }
    )

    return device


def adapter(client: MagicMock) -> HardwareAdapter:
    return HardwareAdapter(
        client=client,
        binding=BINDING,
        expected_identity=IDENTITY,
        expected_model="max",
        expected_version="1.3.21",
    )


def test_sdk_mapping_complete() -> None:
    expected = {
        endpoint.path: endpoint.sdk_method
        for endpoint in ENDPOINTS
        if endpoint.method == "POST"
    }

    assert PREVIEW_WRITE_ENDPOINTS <= expected.keys()
    assert len(PREVIEW_WRITE_ENDPOINTS) == 9
    assert PREVIEW_WRITE_ENDPOINTS.isdisjoint(SDK_METHODS)
    assert dict(SDK_METHODS) == {
        path: method
        for path, method in expected.items()
        if path not in PREVIEW_WRITE_ENDPOINTS
    }
    assert len(SDK_METHODS) == 11

    for method in SDK_METHODS.values():
        assert callable(getattr(PironmanClient, method))


def test_nested_setting() -> None:
    config = {
        "config": {
            "rgb": {"brightness": 25},
        }
    }

    assert extract_setting(config, BINDING) == 25


@pytest.mark.parametrize(
    "config",
    [
        {},
        {"config": None},
        {"config": {"rgb": {}}},
        {"config": {"rgb": {"brightness": True}}},
        {"config": {"rgb": {"brightness": "25"}}},
        {"config": {"rgb": {"brightness": 101}}},
    ],
)
def test_invalid_configuration(
    config: dict[str, object],
) -> None:
    with pytest.raises(ValueError):
        extract_setting(config, BINDING)


@pytest.mark.parametrize(
    ("endpoint", "path", "peripheral"),
    [
        ("shutdown", ("config",), "ws2812"),
        ("set-rgb-brightness", (), "ws2812"),
        ("set-rgb-brightness", ("",), "ws2812"),
        ("set-rgb-brightness", ("rgb",), ""),
    ],
)
def test_invalid_binding(
    endpoint: str,
    path: tuple[str, ...],
    peripheral: str,
) -> None:
    with pytest.raises(ValueError):
        EndpointBinding(endpoint, path, peripheral)


async def test_verified_read(client: MagicMock) -> None:
    assert await adapter(client).read() == 25

    assert client.async_get_device_identity.await_count == 2

    client.async_get_config.assert_awaited_once()

    client.async_post.assert_not_called()


async def test_identity_mismatch(client: MagicMock) -> None:
    client.async_get_device_identity.return_value = "other"

    with pytest.raises(PermissionError):
        await adapter(client).read()

    client.async_get_config.assert_not_called()


async def test_identity_changes_during_read(
    client: MagicMock,
) -> None:
    client.async_get_device_identity.side_effect = [
        IDENTITY,
        "other",
    ]

    with pytest.raises(PermissionError):
        await adapter(client).read()

    client.async_post.assert_not_called()


@pytest.mark.parametrize(
    ("model", "version", "peripherals"),
    [
        ("ultra", "1.3.21", frozenset({"ws2812"})),
        ("max", "unknown", frozenset({"ws2812"})),
        ("max", "1.3.21", frozenset()),
        ("max", "1.3.21", None),
    ],
)
async def test_incompatible_hardware(
    client: MagicMock,
    model: str,
    version: str,
    peripherals: frozenset[str] | None,
) -> None:
    client.async_get_device_metadata.return_value = PironmanDeviceInfo(
        name="Pironman",
        model=model,
        model_id=None,
        version=version,
        device_uid=None,
        peripherals=peripherals,
    )

    with pytest.raises(PermissionError):
        await adapter(client).read()

    client.async_get_config.assert_not_called()
    client.async_post.assert_not_called()


def test_no_write_executor(client: MagicMock) -> None:
    assert not hasattr(adapter(client), "write")


def test_mutable_value_is_copied() -> None:
    pages = ["mix", "ips"]

    binding = EndpointBinding(
        "set-oled-pages",
        ("pages",),
        "oled",
    )

    result = extract_setting(
        {"pages": pages},
        binding,
    )

    assert result == pages
    assert result is not pages
