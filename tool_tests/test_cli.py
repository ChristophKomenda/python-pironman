"""Validate the public installable conformance command."""

import asyncio
import json
import subprocess
import sys

import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from conformance.cli import valid_host, valid_port, valid_timeout


def run_cli(*args):
    """Invoke the module in a clean Python process."""
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "conformance.cli",
            *map(str, args),
        ],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize(
    "host",
    ["localhost", "127.0.0.1", "::1", "pironman.local"],
)
def test_valid_host(host):
    assert valid_host(host) == host


@pytest.mark.parametrize(
    "port",
    ["0", "65536", "-1", "invalid"],
)
def test_invalid_port(port):
    result = run_cli(
        "--host",
        "localhost",
        "--port",
        port,
    )

    assert result.returncode == 2


@pytest.mark.parametrize(
    "timeout",
    ["0", "-1", "nan", "inf", "121"],
)
def test_invalid_timeout(timeout):
    result = run_cli(
        "--host",
        "localhost",
        "--timeout",
        timeout,
    )

    assert result.returncode == 2


@pytest.mark.parametrize(
    "host",
    ["", "http://localhost", "bad host", "host/path"],
)
def test_invalid_host(host):
    result = run_cli("--host", host)

    assert result.returncode == 2


def test_valid_port_and_timeout():
    assert valid_port("34001") == 34001
    assert valid_timeout("10") == 10.0


def test_help_without_hardware():
    result = run_cli("--help")

    assert result.returncode == 0
    assert "--host" in result.stdout
    assert "--strict" in result.stdout


def test_version():
    result = run_cli("--version")

    assert result.returncode == 0
    assert result.stdout.strip()


def test_explicit_target_required():
    result = run_cli()

    assert result.returncode == 2


def test_existing_report_preserved(tmp_path):
    output = tmp_path / "report.json"

    output.write_text("original")

    result = run_cli(
        "--host",
        "localhost",
        "--output",
        output,
    )

    assert result.returncode == 3
    assert output.read_text() == "original"


@pytest.mark.parametrize(
    ("healthy", "expected_code", "expected_outcome"),
    [
        (True, 0, "passed"),
        (False, 1, "failed"),
    ],
)
async def test_real_cli_execution(
    tmp_path,
    healthy,
    expected_code,
    expected_outcome,
):
    """Run the packaged suite against a simulated HTTP API."""
    requests = []

    async def handler(request):
        endpoint = request.path.rsplit("/", 1)[-1]

        requests.append(request.method)

        if request.method != "GET":
            return web.Response(status=405)

        payloads = {
            "get-device-info": {
                "name": "Pironman 5 Max",
                "id": "pironman5-max",
                "version": "test-version",
                "peripherals": ["oled", "ws2812", "storage"],
            },
            "get-data": {
                "cpu_temperature": 42.0,
            }
            if healthy
            else [],
            "get-config": {
                "fan_mode": 0,
            },
            "get-ips": {
                "mac_eth0": "00:11:22:33:44:55",
            },
        }

        if endpoint not in payloads:
            return web.Response(status=404)

        return web.json_response({"status": True, "data": payloads[endpoint]})

    app = web.Application()
    app.router.add_route("*", "/{path:.*}", handler)

    output = tmp_path / "report.json"

    async with TestServer(app) as server:
        process = await asyncio.create_subprocess_exec(
            sys.executable,
            "-m",
            "conformance.cli",
            "--host",
            server.host,
            "--port",
            str(server.port),
            "--strict",
            "--model",
            "max",
            "--output",
            str(output),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=90,
            )
        except TimeoutError:
            process.kill()
            await process.wait()
            raise

    assert process.returncode == expected_code, stdout.decode() + stderr.decode()

    report = json.loads(output.read_text())

    assert report["outcome"] == expected_outcome
    assert report["summary"]["tests"] == 13

    assert report["execution"]["profile"] == "strict"
    assert report["execution"]["expected_model"] == "max"

    assert requests
    assert all(method == "GET" for method in requests)

    assert "00:11:22:33:44:55" not in output.read_text()

    if healthy:
        assert report["summary"]["passed"] == 13
