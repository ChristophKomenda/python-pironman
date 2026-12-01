"""Exercise the actual live suite against a simulated local API."""

import asyncio
import sys
import xml.etree.ElementTree as ET

import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from conformance.report import build_report

DEVICE_INFO = {
    "name": "Pironman 5 Max",
    "id": "pironman5_max",
    "version": "test-version",
    "peripherals": ["oled", "ws2812", "storage"],
}

NETWORK_INFO = {
    "mac_eth0": "00:11:22:33:44:55",
}


async def run_suite(tmp_path, *options):
    """Run the real opt-in suite in an isolated subprocess."""
    report_path = tmp_path / "conformance.xml"

    process = await asyncio.create_subprocess_exec(
        sys.executable,
        "-m",
        "pytest",
        "conformance/",
        "-q",
        "--tb=short",
        f"--junitxml={report_path}",
        *options,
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

    assert report_path.exists(), stdout.decode() + stderr.decode()

    report = build_report(ET.parse(report_path).getroot())

    return process.returncode, report


async def test_explicit_opt_in(tmp_path):
    code, report = await run_suite(tmp_path)

    assert code == 0
    assert report["outcome"] == "not_tested"
    assert report["summary"]["skipped"] == 13


@pytest.mark.parametrize(
    ("mode", "strict", "expected_outcome", "exit_code"),
    [
        ("healthy", True, "passed", 0),
        ("optional_missing", False, "passed_with_skips", 0),
        ("optional_missing", True, "failed", 1),
        ("network_failure", False, "failed", 1),
        ("invalid_measurements", False, "failed", 1),
        ("identity_changes", True, "failed", 1),
        ("invalid_capabilities", False, "failed", 1),
        ("invalid_status", False, "failed", 1),
        ("missing_version", True, "failed", 1),
    ],
)
async def test_live_profiles(
    tmp_path,
    mode,
    strict,
    expected_outcome,
    exit_code,
):
    """Check real suite behavior under representative API failures."""
    requests = []
    network_reads = 0

    async def handler(request):
        nonlocal network_reads

        endpoint = request.path.rsplit("/", 1)[-1]

        requests.append((request.method, endpoint))

        if request.method != "GET":
            return web.Response(status=405)

        if endpoint == "get-device-info":
            data = dict(DEVICE_INFO)

            if mode == "optional_missing":
                data.pop("peripherals")

            elif mode == "invalid_capabilities":
                data["peripherals"] = [42]

            elif mode == "missing_version":
                data.pop("version")

        elif endpoint == "get-data":
            if mode == "invalid_measurements":
                data = []
            else:
                data = {"cpu_temperature": 42.0}

        elif endpoint == "get-config":
            data = {"fan_mode": 0}

        elif endpoint == "get-ips":
            network_reads += 1

            if mode == "optional_missing":
                return web.Response(status=404)

            if mode == "network_failure":
                return web.Response(status=503)

            data = dict(NETWORK_INFO)

            if mode == "identity_changes":
                data["mac_eth0"] = f"00:11:22:33:44:{network_reads:02x}"

        else:
            return web.Response(status=404)

        status = True

        if mode == "invalid_status" and endpoint == "get-device-info":
            status = 1

        return web.json_response({"status": status, "data": data})

    app = web.Application()
    app.router.add_route("*", "/{path:.*}", handler)

    async with TestServer(app) as server:
        options = [
            "--pironman-host",
            server.host,
            "--pironman-port",
            str(server.port),
            "--pironman-model",
            "max",
        ]

        if strict:
            options.append("--pironman-strict")

        code, report = await run_suite(
            tmp_path,
            *options,
        )

    assert code == exit_code, report
    assert report["outcome"] == expected_outcome
    assert report["summary"]["tests"] == 13
    assert requests

    assert all(method == "GET" for method, _ in requests)

    assert {endpoint for _, endpoint in requests} <= {
        "get-device-info",
        "get-data",
        "get-config",
        "get-ips",
    }

    if mode == "healthy":
        assert report["summary"]["passed"] == 13

    if expected_outcome == "failed":
        assert report["summary"]["failures"] > 0
