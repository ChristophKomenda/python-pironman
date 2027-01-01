"""Asynchronous client for the local Pironman REST API."""

import math
from typing import Any, cast

import aiohttp
from yarl import URL

from .const import API_PATH, DEFAULT_PORT, DEFAULT_TIMEOUT
from .device import PironmanAPIInfo, PironmanDeviceInfo
from .exceptions import (
    PironmanAPIError,
    PironmanConnectionError,
    PironmanResponseError,
    PironmanTimeoutError,
)
from .identity import extract_device_identity
from .measurement import PironmanMeasurements


class PironmanClient:
    """Communicate with a Pironman device over its local REST API."""

    def __init__(
        self,
        host: str,
        session: aiohttp.ClientSession,
        *,
        port: int = DEFAULT_PORT,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        """Initialize with an externally managed HTTP session."""
        host = host.strip()

        if not host or any(char in host for char in "/?#@"):
            raise ValueError("Invalid Pironman host")

        if any(char.isspace() for char in host):
            raise ValueError("Invalid Pironman host")

        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("Invalid Pironman API port")

        if isinstance(timeout, bool) or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("Timeout must be finite and positive")

        if host.startswith("[") and host.endswith("]"):
            host = host[1:-1]

        self._session = session
        self._base_url = URL.build(
            scheme="http",
            host=host,
            port=port,
            path=API_PATH,
        )
        self._timeout = aiohttp.ClientTimeout(total=timeout)

    async def _async_get(self, endpoint: str) -> object:
        """Request and validate an API response."""
        try:
            async with self._session.get(
                self._base_url / endpoint,
                timeout=self._timeout,
                allow_redirects=False,
            ) as response:
                if not 200 <= response.status < 300:
                    raise PironmanAPIError(f"{endpoint}: HTTP {response.status}")

                try:
                    result = await response.json()
                except (ValueError, aiohttp.ContentTypeError) as err:
                    raise PironmanResponseError(f"{endpoint}: invalid JSON") from err

        except TimeoutError as err:
            raise PironmanTimeoutError(f"{endpoint}: request timed out") from err

        except aiohttp.ClientError as err:
            raise PironmanConnectionError(f"{endpoint}: connection failed") from err

        if not isinstance(result, dict):
            raise PironmanResponseError(f"{endpoint}: expected JSON object")

        if result.get("status") is not True:
            raise PironmanAPIError(f"{endpoint}: unsuccessful API status")

        if "data" not in result:
            raise PironmanResponseError(f"{endpoint}: missing data field")

        return result["data"]

    async def _async_get_object(
        self,
        endpoint: str,
    ) -> dict[str, Any]:
        """Request an endpoint returning an object."""
        data = await self._async_get(endpoint)

        if not isinstance(data, dict):
            raise PironmanResponseError(f"{endpoint}: expected object data")

        return cast(dict[str, Any], data)

    async def async_get_device_info(self) -> dict[str, Any]:
        """Return device metadata."""
        return await self._async_get_object("get-device-info")

    async def async_get_api_info(self) -> PironmanAPIInfo:
        """Read optional version metadata; older dashboards may return 404."""
        return PironmanAPIInfo.from_api(await self._async_get_object("get-api-info"))

    async def async_get_data(self) -> dict[str, Any]:
        """Return current hardware measurements."""
        return await self._async_get_object("get-data")

    async def async_get_measurements(self) -> PironmanMeasurements:
        """Return a typed snapshot of current hardware measurements."""
        return PironmanMeasurements(await self.async_get_data())

    async def async_get_config(self) -> dict[str, Any]:
        """Return device configuration."""
        return await self._async_get_object("get-config")

    async def async_get_ips(self) -> object:
        """Return optional network interface information."""
        return await self._async_get("get-ips")

    async def async_get_device_identity(self) -> str | None:
        """Return the Ethernet MAC identity candidate from the API."""
        return extract_device_identity(await self.async_get_ips())

    async def async_get_device_metadata(self) -> PironmanDeviceInfo:
        """Return typed device identity and capability metadata."""
        data = await self.async_get_device_info()
        return PironmanDeviceInfo.from_api(data)

    async def async_post(
        self,
        endpoint: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Execute a supported write operation without automatic retries."""
        supported = {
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
            "set-temperature-unit",
            "set-rgb-led-count",
            "set-rgb-matrix-enable",
            "set-rgb-matrix-style",
            "set-rgb-matrix-color",
            "set-rgb-matrix-color2",
            "set-rgb-matrix-brightness",
            "set-rgb-matrix-speed",
            "set-oled-disk",
        }

        if endpoint not in supported:
            raise ValueError("Unsupported Pironman write endpoint")

        try:
            async with self._session.post(
                self._base_url / endpoint,
                json=payload,
                timeout=self._timeout,
                allow_redirects=False,
            ) as response:
                if not 200 <= response.status < 300:
                    raise PironmanAPIError(f"{endpoint}: HTTP {response.status}")

                try:
                    result = await response.json()
                except (ValueError, aiohttp.ContentTypeError) as err:
                    raise PironmanResponseError(f"{endpoint}: invalid JSON") from err

        except TimeoutError as err:
            raise PironmanTimeoutError(f"{endpoint}: request timed out") from err

        except aiohttp.ClientError as err:
            raise PironmanConnectionError(f"{endpoint}: connection failed") from err

        if not isinstance(result, dict):
            raise PironmanResponseError(f"{endpoint}: expected JSON object")

        if result.get("status") is not True:
            raise PironmanAPIError(f"{endpoint}: unsuccessful API status")

        return cast(dict[str, Any], result)

    async def async_set_fan_mode(self, mode: int) -> dict[str, Any]:
        """Set the GPIO fan operating mode."""
        if type(mode) is not int or mode not in range(5):
            raise ValueError("Fan mode must be an integer from 0 to 4")

        return await self.async_post("set-fan-mode", {"fan_mode": mode})

    async def async_set_fan_led(self, mode: str) -> dict[str, Any]:
        """Set the GPIO fan LED mode."""
        if mode not in ("on", "off", "follow"):
            raise ValueError("Unsupported fan LED mode")

        return await self.async_post("set-fan-led", {"led": mode})

    async def async_set_rgb_enabled(self, enabled: bool) -> dict[str, Any]:
        """Enable or disable RGB lighting."""
        if not isinstance(enabled, bool):
            raise ValueError("RGB enabled must be boolean")

        return await self.async_post("set-rgb-enable", {"enable": enabled})

    async def async_set_rgb_color(self, color: str) -> dict[str, Any]:
        """Set an RGB color in hexadecimal notation."""
        if (
            not isinstance(color, str)
            or len(color) != 7
            or not color.startswith("#")
            or any(c not in "0123456789abcdefABCDEF" for c in color[1:])
        ):
            raise ValueError("RGB color must use #RRGGBB notation")

        return await self.async_post("set-rgb-color", {"color": color.lower()})

    async def async_set_rgb_brightness(self, brightness: int) -> dict[str, Any]:
        """Set RGB brightness from 0 to 100."""
        if type(brightness) is not int or not 0 <= brightness <= 100:
            raise ValueError("Brightness must be an integer from 0 to 100")

        return await self.async_post("set-rgb-brightness", {"brightness": brightness})

    async def async_set_rgb_style(self, style: str) -> dict[str, Any]:
        """Set the RGB animation style."""
        if style not in (
            "solid",
            "breathing",
            "flow",
            "flow_reverse",
            "rainbow",
            "rainbow_reverse",
            "hue_cycle",
        ):
            raise ValueError("Unsupported RGB style")

        return await self.async_post("set-rgb-style", {"style": style})

    async def async_set_rgb_speed(self, speed: int) -> dict[str, Any]:
        """Set RGB effect speed from 0 to 100."""
        if type(speed) is not int or not 0 <= speed <= 100:
            raise ValueError("RGB speed must be an integer from 0 to 100")

        return await self.async_post("set-rgb-speed", {"speed": speed})

    async def async_set_oled_enabled(self, enabled: bool) -> dict[str, Any]:
        """Enable or disable the OLED display."""
        if not isinstance(enabled, bool):
            raise ValueError("OLED enabled must be boolean")

        return await self.async_post("set-oled-enable", {"enable": enabled})

    async def async_set_oled_rotation(self, rotation: int) -> dict[str, Any]:
        """Set OLED rotation to 0 or 180 degrees."""
        if type(rotation) is not int or rotation not in (0, 180):
            raise ValueError("OLED rotation must be 0 or 180")

        return await self.async_post("set-oled-rotation", {"rotation": rotation})

    async def async_set_oled_pages(self, pages: list[str]) -> dict[str, Any]:
        """Set the OLED page sequence."""
        if not isinstance(pages, list) or not pages:
            raise ValueError("OLED pages must be a non-empty list")

        if not all(page in ("mix", "performance", "ips", "disk") for page in pages):
            raise ValueError("Unsupported OLED page")

        return await self.async_post("set-oled-pages", {"pages": pages})

    async def async_set_oled_sleep_timeout(self, timeout: int) -> dict[str, Any]:
        """Set OLED sleep timeout in seconds."""
        if type(timeout) is not int or timeout < 0:
            raise ValueError("OLED timeout must be a non-negative integer")

        return await self.async_post("set-oled-sleep-timeout", {"timeout": timeout})

    async def async_set_temperature_unit(self, unit: str) -> dict[str, Any]:
        """Set the vendor temperature unit to C or F (preview)."""
        if not isinstance(unit, str) or unit.upper() not in ("C", "F"):
            raise ValueError("Temperature unit must be C or F")

        return await self.async_post("set-temperature-unit", {"unit": unit.upper()})

    async def async_set_rgb_led_count(self, count: int) -> dict[str, Any]:
        """Set LED count; callers must check device-specific limits (preview)."""
        if type(count) is not int or count < 1:
            raise ValueError("RGB LED count must be a positive integer")

        return await self.async_post("set-rgb-led-count", {"led_count": count})

    async def async_set_rgb_matrix_enabled(self, enabled: bool) -> dict[str, Any]:
        """Enable or disable the RGB matrix (preview)."""
        if not isinstance(enabled, bool):
            raise ValueError("RGB matrix enabled must be boolean")

        return await self.async_post("set-rgb-matrix-enable", {"enable": enabled})

    async def async_set_rgb_matrix_style(self, style: str) -> dict[str, Any]:
        """Set an RGB matrix effect supported by the vendor (preview)."""
        if style not in (
            "solid",
            "breathing",
            "rainbow",
            "rainbow_reverse",
            "spin",
            "dual_spin",
            "rainbow_spin",
            "shift_spin",
        ):
            raise ValueError("Unsupported RGB matrix style")

        return await self.async_post("set-rgb-matrix-style", {"style": style})

    @staticmethod
    def _normalize_matrix_color(color: str) -> str:
        """Validate and normalize an RGB matrix color."""
        if (
            not isinstance(color, str)
            or len(color) != 7
            or not color.startswith("#")
            or any(c not in "0123456789abcdefABCDEF" for c in color[1:])
        ):
            raise ValueError("RGB matrix color must use #RRGGBB notation")

        return color.lower()

    async def async_set_rgb_matrix_color(self, color: str) -> dict[str, Any]:
        """Set the primary RGB matrix color (preview)."""
        return await self.async_post(
            "set-rgb-matrix-color", {"color": self._normalize_matrix_color(color)}
        )

    async def async_set_rgb_matrix_color2(self, color: str) -> dict[str, Any]:
        """Set the secondary RGB matrix color (preview)."""
        return await self.async_post(
            "set-rgb-matrix-color2", {"color": self._normalize_matrix_color(color)}
        )

    async def async_set_rgb_matrix_brightness(self, brightness: int) -> dict[str, Any]:
        """Set RGB matrix brightness from 0 to 100 (preview)."""
        if type(brightness) is not int or not 0 <= brightness <= 100:
            raise ValueError("Matrix brightness must be an integer from 0 to 100")

        return await self.async_post(
            "set-rgb-matrix-brightness", {"brightness": brightness}
        )

    async def async_set_rgb_matrix_speed(self, speed: int) -> dict[str, Any]:
        """Set RGB matrix effect speed from 0 to 100 (preview)."""
        if type(speed) is not int or not 0 <= speed <= 100:
            raise ValueError("Matrix speed must be an integer from 0 to 100")

        return await self.async_post("set-rgb-matrix-speed", {"speed": speed})

    async def async_set_oled_disk(self, disk: str | None) -> dict[str, Any]:
        """Select a vendor-reported disk or aggregate (legacy API preview)."""
        if disk is not None and (
            not isinstance(disk, str)
            or not disk
            or disk != disk.strip()
            or not disk.isprintable()
        ):
            raise ValueError("OLED disk must be a non-empty disk name or None")

        return await self.async_post("set-oled-disk", {"disk": disk})
