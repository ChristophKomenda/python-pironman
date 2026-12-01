"""Additional failure-path tests for the conformance toolkit."""

import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from conformance import cli
from conformance.compatibility import (
    compare_records,
    make_record,
    validate_record,
)
from conformance.report import build_report


def make_xml(statuses):
    """Build representative JUnit results."""
    root = ET.Element(
        "testsuite",
        {
            "tests": str(len(statuses)),
            "failures": str(statuses.count("failure")),
            "errors": str(statuses.count("error")),
            "skipped": str(statuses.count("skipped")),
        },
    )

    for index, status in enumerate(statuses):
        case = ET.SubElement(
            root,
            "testcase",
            {"name": f"test_contract_{index}"},
        )

        if status != "passed":
            ET.SubElement(case, status)

    return root


def parse_args(tmp_path, *extra):
    """Construct validated command arguments."""
    return cli.create_parser().parse_args(
        [
            "--host",
            "127.0.0.1",
            "--output",
            str(tmp_path / "report.json"),
            *extra,
        ]
    )


def fake_execution(
    monkeypatch,
    statuses,
    returncode=0,
):
    """Simulate pytest execution and JUnit output."""

    def run(command, **kwargs):
        junit_arg = next(item for item in command if item.startswith("--junitxml="))

        junit = Path(junit_arg.split("=", 1)[1])

        ET.ElementTree(make_xml(statuses)).write(junit)

        return subprocess.CompletedProcess(
            command,
            returncode,
            stdout="",
            stderr="",
        )

    monkeypatch.setattr(cli.subprocess, "run", run)


def test_missing_optional_dependencies(
    monkeypatch,
    tmp_path,
):
    monkeypatch.setattr(
        cli.importlib.util,
        "find_spec",
        lambda name: None,
    )

    with pytest.raises(
        RuntimeError,
        match="conformance",
    ):
        cli.run_validation(parse_args(tmp_path))


@pytest.mark.parametrize("returncode", [2, 3, 4, 5])
def test_unexpected_pytest_exit(
    monkeypatch,
    tmp_path,
    returncode,
):
    fake_execution(
        monkeypatch,
        ["passed"] * 13,
        returncode,
    )

    with pytest.raises(
        RuntimeError,
        match="execution failed",
    ):
        cli.run_validation(parse_args(tmp_path))


def test_incomplete_execution(monkeypatch, tmp_path):
    fake_execution(monkeypatch, ["passed"] * 12)

    with pytest.raises(
        RuntimeError,
        match="Incomplete",
    ):
        cli.run_validation(parse_args(tmp_path))


@pytest.mark.parametrize(
    ("statuses", "returncode"),
    [
        (["passed"] * 13, 1),
        (["failure"] + ["passed"] * 12, 0),
    ],
)
def test_inconsistent_exit_status(
    monkeypatch,
    tmp_path,
    statuses,
    returncode,
):
    fake_execution(
        monkeypatch,
        statuses,
        returncode,
    )

    with pytest.raises(
        RuntimeError,
        match="Inconsistent",
    ):
        cli.run_validation(parse_args(tmp_path))


def test_strict_profile_rejects_skips(
    monkeypatch,
    tmp_path,
):
    fake_execution(
        monkeypatch,
        ["skipped"] + ["passed"] * 12,
    )

    with pytest.raises(
        RuntimeError,
        match="Unexpected skipped",
    ):
        cli.run_validation(parse_args(tmp_path, "--strict"))


def test_standard_profile_all_skipped(
    monkeypatch,
    tmp_path,
):
    fake_execution(monkeypatch, ["skipped"] * 13)

    result = cli.run_validation(parse_args(tmp_path))

    assert result == 2

    report = json.loads((tmp_path / "report.json").read_text())

    assert report["outcome"] == "not_tested"


def test_standard_profile_optional_skips(
    monkeypatch,
    tmp_path,
):
    fake_execution(
        monkeypatch,
        ["skipped"] + ["passed"] * 12,
    )

    result = cli.run_validation(parse_args(tmp_path))

    assert result == 0

    report = json.loads((tmp_path / "report.json").read_text())

    assert report["outcome"] == "passed_with_skips"


@pytest.mark.parametrize(
    "error",
    [
        RuntimeError("Simulated execution failure"),
        OSError("Simulated filesystem failure"),
        ValueError("Invalid report"),
        ET.ParseError("Invalid XML"),
        subprocess.TimeoutExpired("pytest", 10),
    ],
)
def test_cli_error_handling(
    monkeypatch,
    tmp_path,
    error,
):
    parser = cli.create_parser()
    arguments = parse_args(tmp_path)

    monkeypatch.setattr(
        parser,
        "parse_args",
        lambda: arguments,
    )

    monkeypatch.setattr(
        cli,
        "create_parser",
        lambda: parser,
    )

    def fail(_args):
        raise error

    monkeypatch.setattr(
        cli,
        "run_validation",
        fail,
    )

    assert cli.main() == 3


def compatibility_record(statuses, **overrides):
    metadata = {
        "model": "max",
        "software_version": "test-version",
        "sdk_version": "0.3.1",
        "profile": "strict",
        "suite_revision": "test-revision",
    }

    metadata.update(overrides)

    return make_record(
        build_report(make_xml(statuses)),
        **metadata,
    )


@pytest.mark.parametrize(
    "record",
    [
        None,
        [],
        "invalid",
        {},
        {"schema_version": True},
        {"schema_version": 2},
    ],
)
def test_invalid_compatibility_record(record):
    with pytest.raises(ValueError):
        validate_record(record)


def test_failed_candidate_not_hidden():
    baseline = compatibility_record(["passed", "failure", "failure"])

    candidate = compatibility_record(["passed", "passed", "failure"])

    result = compare_records(
        baseline,
        candidate,
    )

    assert result["outcome"] == "candidate_failed"
    assert len(result["improvements"]) == 1
    assert len(result["unresolved_failures"]) == 1
