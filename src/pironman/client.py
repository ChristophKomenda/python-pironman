"""Asynchronous client for the local Pironman REST API."""

from typing import Any, cast

import aiohttp
from yarl import URL

from .const import API_PATH, DEFAULT_PORT, DEFAULT_TIMEOUT
from .device import PironmanDeviceInfo
from .exceptions import (
    PironmanAPIError,
    PironmanConnectionError,
    PironmanResponseError,
    PironmanTimeoutError,
)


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

        if not 1 <= port <= 65535:
            raise ValueError("Invalid Pironman API port")

        if timeout <= 0:
            raise ValueError("Timeout must be positive")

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

    async def async_get_data(self) -> dict[str, Any]:
        """Return current hardware measurements."""
        return await self._async_get_object("get-data")

    async def async_get_config(self) -> dict[str, Any]:
        """Return device configuration."""
        return await self._async_get_object("get-config")

    async def async_get_ips(self) -> object:
        """Return optional network interface information."""
        return await self._async_get("get-ips")

    async def async_get_device_metadata(self) -> PironmanDeviceInfo:
        """Return typed device identity and capability metadata."""
        data = await self.async_get_device_info()
        return PironmanDeviceInfo.from_api(data)
