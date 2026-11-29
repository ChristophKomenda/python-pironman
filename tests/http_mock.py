"""HTTP test doubles using the public aiohttp session API."""

import json
from unittest.mock import AsyncMock, MagicMock, patch

import aiohttp


class aioresponses:
    """Mock public GET requests without private aiohttp internals."""

    def __init__(self):
        self.routes = {}
        self.patcher = None

    def get(
        self,
        url,
        *,
        payload=None,
        status=200,
        body="",
        content_type="application/json",
        exception=None,
    ):
        """Register a simulated HTTP response."""
        self.routes[str(url)] = (
            payload,
            status,
            body,
            exception,
        )

    def request(self, url, **kwargs):
        """Return a simulated HTTP context manager."""
        key = str(url)

        if key not in self.routes:
            raise AssertionError(f"Unexpected GET request: {key}")

        payload, status, body, exception = self.routes.pop(key)

        response = MagicMock()
        response.status = status
        response.json = AsyncMock()

        if payload is not None:
            response.json.return_value = payload
        else:
            try:
                response.json.return_value = json.loads(body)
            except ValueError as err:
                response.json.side_effect = err

        context = MagicMock()
        context.__aenter__ = AsyncMock(return_value=response)
        context.__aexit__ = AsyncMock(return_value=False)

        if exception is not None:
            context.__aenter__.side_effect = exception

        return context

    def __enter__(self):
        """Patch the public HTTP GET method."""
        self.patcher = patch.object(
            aiohttp.ClientSession,
            "get",
            side_effect=self.request,
        )
        self.patcher.start()
        return self

    def __exit__(self, *args):
        """Restore the HTTP GET method."""
        if self.patcher is not None:
            self.patcher.stop()
