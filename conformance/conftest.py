"""Explicit opt-in configuration for live API testing."""

from typing import TypedDict

import pytest


class LiveOptions(TypedDict):
    host: str
    port: int
    timeout: float
    strict: bool
    model: str | None


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register live hardware options."""
    group = parser.getgroup("pironman-conformance")

    group.addoption(
        "--pironman-host",
        default=None,
        help="Explicit Pironman API hostname or IP address",
    )

    group.addoption(
        "--pironman-port",
        type=int,
        default=34001,
        help="Pironman REST API port",
    )

    group.addoption(
        "--pironman-timeout",
        type=float,
        default=10.0,
        help="Request timeout in seconds",
    )

    group.addoption(
        "--pironman-strict",
        action="store_true",
        default=False,
        help="Require optional metadata and Ethernet identity",
    )

    group.addoption(
        "--pironman-model",
        default=None,
        help="Expected normalized model identifier",
    )


@pytest.fixture
def live_options(request: pytest.FixtureRequest) -> LiveOptions:
    """Require an explicitly supplied hardware endpoint."""
    config = request.config

    host = config.getoption("--pironman-host")

    if not host:
        pytest.skip("Live testing requires --pironman-host")

    port = config.getoption("--pironman-port")
    timeout = config.getoption("--pironman-timeout")

    if not 1 <= port <= 65535:
        pytest.fail("Invalid API port")

    if timeout <= 0:
        pytest.fail("Invalid API timeout")

    return {
        "host": host,
        "port": port,
        "timeout": timeout,
        "strict": config.getoption("--pironman-strict"),
        "model": config.getoption("--pironman-model"),
    }
