"""Installable read-only Pironman conformance command."""

import argparse
import importlib.util
import json
import math
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from importlib.metadata import version
from pathlib import Path

from .report import build_report

EXPECTED_TESTS = 13


def valid_port(value: str) -> int:
    """Validate an explicit API port."""
    port = int(value)

    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError("Port must be 1-65535")

    return port


def valid_timeout(value: str) -> float:
    """Require a finite, positive timeout."""
    timeout = float(value)

    if not math.isfinite(timeout) or not 0 < timeout <= 120:
        raise argparse.ArgumentTypeError(
            "Timeout must be greater than 0 and at most 120 seconds"
        )

    return timeout


def valid_host(value: str) -> str:
    """Require an explicit hostname or IP address."""
    if (
        not value
        or any(char.isspace() for char in value)
        or any(char in value for char in "/?#@")
        or value.startswith("-")
    ):
        raise argparse.ArgumentTypeError("Invalid host")

    return value


def create_parser() -> argparse.ArgumentParser:
    """Configure the public command-line interface."""
    parser = argparse.ArgumentParser(
        prog="pironman-conformance",
        description="Read-only Pironman REST API conformance testing",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=version("python-pironman"),
    )

    parser.add_argument(
        "--host",
        required=True,
        type=valid_host,
    )

    parser.add_argument(
        "--port",
        type=valid_port,
        default=34001,
    )

    parser.add_argument(
        "--timeout",
        type=valid_timeout,
        default=10.0,
    )

    parser.add_argument(
        "--model",
        choices=("base", "mini", "max", "pro_max", "ultra"),
    )

    parser.add_argument(
        "--strict",
        action="store_true",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("conformance-report.json"),
    )

    return parser


def run_validation(args: argparse.Namespace) -> int:
    """Run only the packaged live suite in an isolated directory."""
    if any(
        importlib.util.find_spec(module) is None
        for module in ("pytest", "pytest_asyncio")
    ):
        raise RuntimeError("Install python-pironman with the [conformance] extra")

    output = args.output.resolve()

    if output.exists():
        raise FileExistsError("Output already exists; choose a new report filename")

    suite = Path(__file__).resolve().parent

    env = os.environ.copy()

    env.pop("PYTEST_ADDOPTS", None)
    env.pop("PYTEST_PLUGINS", None)
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"

    with tempfile.TemporaryDirectory(prefix="pironman-conformance-") as directory:
        work = Path(directory)

        config = work / "pytest.ini"

        config.write_text(
            "[pytest]\n"
            "asyncio_mode = auto\n"
            "asyncio_default_fixture_loop_scope = function\n"
        )

        junit = work / "results.xml"

        command = [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "pytest_asyncio.plugin",
            "-c",
            str(config),
            f"--confcutdir={suite}",
            str(suite / "test_live_api.py"),
            "--pironman-host",
            args.host,
            "--pironman-port",
            str(args.port),
            "--pironman-timeout",
            str(args.timeout),
            f"--junitxml={junit}",
            "-q",
            "--tb=no",
            "-p",
            "no:cacheprovider",
        ]

        if args.model is not None:
            command.extend(["--pironman-model", args.model])

        if args.strict:
            command.append("--pironman-strict")

        result = subprocess.run(
            command,
            cwd=work,
            env=env,
            capture_output=True,
            text=True,
            check=False,
            timeout=max(90, args.timeout * 100),
        )

        if result.returncode not in (0, 1):
            raise RuntimeError("Conformance test execution failed")

        report = build_report(ET.parse(junit).getroot())

    summary = report["summary"]

    if summary["tests"] != EXPECTED_TESTS:
        raise RuntimeError("Incomplete conformance test execution")

    if result.returncode == 1 and report["outcome"] != "failed":
        raise RuntimeError("Inconsistent test execution result")

    if result.returncode == 0 and report["outcome"] == "failed":
        raise RuntimeError("Inconsistent test execution result")

    if args.strict and summary["skipped"]:
        raise RuntimeError("Unexpected skipped strict-profile tests")

    report["execution"] = {
        "sdk_version": version("python-pironman"),
        "profile": "strict" if args.strict else "standard",
        "expected_model": args.model,
    }

    text = json.dumps(report, indent=2)

    with output.open("x", encoding="utf-8") as file:
        file.write(text + "\n")

    print(text)

    if report["outcome"] == "failed":
        return 1

    if report["outcome"] == "not_tested":
        return 2

    return 0


def main() -> int:
    """Execute the CLI and return a documented exit status."""
    parser = create_parser()
    args = parser.parse_args()

    try:
        return run_validation(args)

    except FileExistsError:
        print(
            "ERROR: Report already exists",
            file=sys.stderr,
        )
        return 3

    except (
        RuntimeError,
        OSError,
        ValueError,
        ET.ParseError,
        subprocess.TimeoutExpired,
    ) as error:
        if isinstance(error, RuntimeError):
            print(f"ERROR: {error}", file=sys.stderr)
        else:
            print(
                "ERROR: Unable to complete conformance validation",
                file=sys.stderr,
            )

        return 3


if __name__ == "__main__":
    raise SystemExit(main())
