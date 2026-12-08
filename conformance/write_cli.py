"""Read-only CLI for write conformance planning."""

import argparse
import asyncio
import json
import os
import re
import sys
from importlib.metadata import version
from pathlib import Path

import aiohttp

from conformance.cli import (
    valid_host,
    valid_port,
    valid_timeout,
)
from conformance.write_planning import (
    PlanReport,
    build_write_plan,
)
from conformance.write_policy import WriteProfile
from pironman import PironmanClient


def valid_identity(value: str) -> str:
    """Require a canonical Ethernet identity candidate."""
    if (
        re.fullmatch(
            r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}",
            value,
        )
        is None
    ):
        raise argparse.ArgumentTypeError("Expected canonical lowercase Ethernet MAC")

    return value


def create_parser() -> argparse.ArgumentParser:
    """Configure the write planning interface."""
    parser = argparse.ArgumentParser(
        prog="pironman-write-conformance",
        description=("Read-only planning for hardware write conformance"),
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
        "--expected-identity",
        required=True,
        type=valid_identity,
    )

    parser.add_argument(
        "--profile",
        choices=("write-safe", "write-full"),
        default="write-safe",
    )

    parser.add_argument(
        "--state-directory",
        required=True,
        type=Path,
    )

    parser.add_argument(
        "--output",
        required=True,
        type=Path,
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Read-only planning is always enforced",
    )

    return parser


async def run_plan(
    args: argparse.Namespace,
) -> PlanReport:
    """Connect to one explicitly authorized device."""

    async with aiohttp.ClientSession(
        trust_env=False,
    ) as session:
        client = PironmanClient(
            args.host,
            session,
            port=args.port,
            timeout=args.timeout,
        )

        return await build_write_plan(
            client=client,
            expected_identity=args.expected_identity,
            state_directory=args.state_directory,
            profile=WriteProfile(args.profile),
        )


def save_report(
    output: Path,
    report: PlanReport,
) -> None:
    """Write a private report without overwriting existing files."""

    text = json.dumps(
        report,
        indent=2,
        allow_nan=False,
    )

    fd = os.open(
        output,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL,
        0o600,
    )

    with os.fdopen(
        fd,
        "w",
        encoding="utf-8",
    ) as file:
        file.write(text + "\n")
        file.flush()
        os.fsync(file.fileno())


def main() -> int:
    """Execute read-only planning and return an exit status."""

    args = create_parser().parse_args()

    try:
        if args.output.exists() or args.output.is_symlink():
            raise FileExistsError

        report = asyncio.run(run_plan(args))

        save_report(args.output, report)

        print(json.dumps(report, indent=2))

        return 0 if report["outcome"] == "planned" else 1

    except KeyboardInterrupt:
        print(
            "ERROR: Planning interrupted",
            file=sys.stderr,
        )
        return 130

    except Exception:
        print(
            "ERROR: Unable to complete write planning",
            file=sys.stderr,
        )
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
