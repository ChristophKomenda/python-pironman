"""Verify CLI safety and report handling."""

import stat
from pathlib import Path

import pytest

from conformance.write_cli import (
    create_parser,
    save_report,
)
from conformance.write_planning import PlanReport

ARGS = [
    "--host",
    "192.0.2.10",
    "--expected-identity",
    "00:11:22:33:44:55",
    "--state-directory",
    "/tmp/pironman-test-state",
    "--output",
    "/tmp/pironman-test-report.json",
]


def test_default_profile() -> None:
    args = create_parser().parse_args(ARGS)
    assert args.profile == "write-safe"


def test_live_write_flag_rejected() -> None:
    with pytest.raises(SystemExit) as exc:
        create_parser().parse_args(ARGS + ["--allow-writes"])

    assert exc.value.code == 2


def test_invalid_identity_rejected() -> None:
    args = ARGS.copy()
    args[3] = "invalid"

    with pytest.raises(SystemExit):
        create_parser().parse_args(args)


def test_private_report(tmp_path: Path) -> None:
    output = tmp_path / "report.json"

    report: PlanReport = {
        "schema_version": 1,
        "operation": "write-dry-run",
        "profile": "write-safe",
        "model": "max",
        "vendor_version": "1.3.21",
        "outcome": "planned",
        "writes_performed": 0,
        "recovery_pending": False,
        "summary": {},
        "endpoints": [],
    }

    save_report(output, report)

    assert stat.S_IMODE(output.stat().st_mode) == 0o600

    original = output.read_bytes()

    with pytest.raises(FileExistsError):
        save_report(output, report)

    assert output.read_bytes() == original
