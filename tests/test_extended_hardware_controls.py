"""Offline HTTP contract tests for extended hardware preview controls."""

from unittest.mock import AsyncMock, MagicMock

import aiohttp
import pytest

from pironman import PironmanAPIError, PironmanClient

HOST = "pironman.test"
BASE = f"http://{HOST}:34001/api/v1.0"


@pytest.mark.parametrize(
    ("method", "value", "endpoint", "payload"),
    [
        (
            "async_set_temperature_unit",
            "c",
            "set-temperature-unit",
            {"unit": "C"},
        ),
        (
            "async_set_temperature_unit",
            "F",
            "set-temperature-unit",
            {"unit": "F"},
        ),
        (
            "async_set_rgb_led_count",
            1,
            "set-rgb-led-count",
            {"led_count": 1},
        ),
        (
            "async_set_rgb_led_count",
            12,
            "set-rgb-led-count",
            {"led_count": 12},
        ),
        (
            "async_set_rgb_matrix_enabled",
            True,
            "set-rgb-matrix-enable",
            {"enable": True},
        ),
        (
            "async_set_rgb_matrix_enabled",
            False,
            "set-rgb-matrix-enable",
            {"enable": False},
        ),
        (
            "async_set_rgb_matrix_style",
            "solid",
            "set-rgb-matrix-style",
            {"style": "solid"},
        ),
        (
            "async_set_rgb_matrix_style",
            "breathing",
            "set-rgb-matrix-style",
            {"style": "breathing"},
        ),
        (
            "async_set_rgb_matrix_style",
            "rainbow",
            "set-rgb-matrix-style",
            {"style": "rainbow"},
        ),
        (
            "async_set_rgb_matrix_style",
            "rainbow_reverse",
            "set-rgb-matrix-style",
            {"style": "rainbow_reverse"},
        ),
        (
            "async_set_rgb_matrix_style",
            "spin",
            "set-rgb-matrix-style",
            {"style": "spin"},
        ),
        (
            "async_set_rgb_matrix_style",
            "dual_spin",
            "set-rgb-matrix-style",
            {"style": "dual_spin"},
        ),
        (
            "async_set_rgb_matrix_style",
            "rainbow_spin",
            "set-rgb-matrix-style",
            {"style": "rainbow_spin"},
        ),
        (
            "async_set_rgb_matrix_style",
            "shift_spin",
            "set-rgb-matrix-style",
            {"style": "shift_spin"},
        ),
        (
            "async_set_rgb_matrix_color",
            "#aBcD12",
            "set-rgb-matrix-color",
            {"color": "#abcd12"},
        ),
        (
            "async_set_rgb_matrix_color2",
            "#ABCDEF",
            "set-rgb-matrix-color2",
            {"color": "#abcdef"},
        ),
        (
            "async_set_rgb_matrix_brightness",
            0,
            "set-rgb-matrix-brightness",
            {"brightness": 0},
        ),
        (
            "async_set_rgb_matrix_speed",
            0,
            "set-rgb-matrix-speed",
            {"speed": 0},
        ),
        (
            "async_set_rgb_matrix_brightness",
            100,
            "set-rgb-matrix-brightness",
            {"brightness": 100},
        ),
        (
            "async_set_rgb_matrix_speed",
            100,
            "set-rgb-matrix-speed",
            {"speed": 100},
        ),
        (
            "async_set_oled_disk",
            None,
            "set-oled-disk",
            {"disk": None},
        ),
        (
            "async_set_oled_disk",
            "total",
            "set-oled-disk",
            {"disk": "total"},
        ),
        (
            "async_set_oled_disk",
            "nvme0n1",
            "set-oled-disk",
            {"disk": "nvme0n1"},
        ),
    ],
)
async def test_preview_write_contract(
    method: str, value: object, endpoint: str, payload: dict[str, object]
) -> None:
    session = MagicMock(spec=aiohttp.ClientSession)
    response = MagicMock()
    response.status = 200
    response.json = AsyncMock(return_value={"status": True, "data": "OK"})
    session.post.return_value.__aenter__.return_value = response
    client = PironmanClient(HOST, session)

    assert await getattr(client, method)(value) == {"status": True, "data": "OK"}
    session.post.assert_called_once()
    args, kwargs = session.post.call_args
    assert str(args[0]) == f"{BASE}/{endpoint}"
    assert kwargs["json"] == payload
    assert kwargs["allow_redirects"] is False
    session.get.assert_not_called()


@pytest.mark.parametrize(
    ("method", "value"),
    [
        ("async_set_temperature_unit", None),
        ("async_set_temperature_unit", "K"),
        ("async_set_temperature_unit", "Celsius"),
        ("async_set_rgb_led_count", True),
        ("async_set_rgb_led_count", 0),
        ("async_set_rgb_led_count", -1),
        ("async_set_rgb_led_count", 1.5),
        ("async_set_rgb_matrix_enabled", 1),
        ("async_set_rgb_matrix_enabled", "true"),
        ("async_set_rgb_matrix_enabled", None),
        ("async_set_rgb_matrix_style", "flow"),
        ("async_set_rgb_matrix_style", "unknown"),
        ("async_set_rgb_matrix_style", None),
        ("async_set_rgb_matrix_color", None),
        ("async_set_rgb_matrix_color2", None),
        ("async_set_rgb_matrix_color", "#123"),
        ("async_set_rgb_matrix_color2", "#123"),
        ("async_set_rgb_matrix_color", "1234567"),
        ("async_set_rgb_matrix_color2", "1234567"),
        ("async_set_rgb_matrix_color", "#12345g"),
        ("async_set_rgb_matrix_color2", "#12345g"),
        ("async_set_rgb_matrix_brightness", True),
        ("async_set_rgb_matrix_speed", True),
        ("async_set_rgb_matrix_brightness", -1),
        ("async_set_rgb_matrix_speed", -1),
        ("async_set_rgb_matrix_brightness", 101),
        ("async_set_rgb_matrix_speed", 101),
        ("async_set_rgb_matrix_brightness", 0.5),
        ("async_set_rgb_matrix_speed", 0.5),
        ("async_set_oled_disk", 1),
        ("async_set_oled_disk", ""),
        ("async_set_oled_disk", "   "),
        ("async_set_oled_disk", " sda"),
        ("async_set_oled_disk", "sda\n"),
        ("async_set_oled_disk", "sd\u0000a"),
    ],
)
async def test_preview_invalid_arguments(method: str, value: object) -> None:
    session = MagicMock(spec=aiohttp.ClientSession)
    client = PironmanClient(HOST, session)

    with pytest.raises(ValueError):
        await getattr(client, method)(value)

    session.post.assert_not_called()
    session.get.assert_not_called()


async def test_preview_failure_is_not_retried() -> None:
    session = MagicMock(spec=aiohttp.ClientSession)
    response = MagicMock()
    response.status = 200
    response.json = AsyncMock(return_value={"status": False, "error": "Unsupported"})
    session.post.return_value.__aenter__.return_value = response
    client = PironmanClient(HOST, session)

    with pytest.raises(PironmanAPIError):
        await client.async_set_rgb_matrix_enabled(True)

    session.post.assert_called_once()
    session.get.assert_not_called()
