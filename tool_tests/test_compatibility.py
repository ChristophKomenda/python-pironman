"""Regression tests for offline compatibility comparisons."""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest

from conformance.compatibility import (
    compare_records,
    make_record,
    render_matrix,
    validate_record,
)
from conformance.report import build_report


def make_report(statuses):
    """Create a validated conformance report."""
    root = ET.Element(
        "testsuite",
        {
            "tests": str(len(statuses)),
            "failures": str(list(statuses.values()).count("failure")),
            "errors": str(list(statuses.values()).count("error")),
            "skipped": str(list(statuses.values()).count("skipped")),
        },
    )

    for name, status in statuses.items():
        case = ET.SubElement(root, "testcase", {"name": name})

        if status != "passed":
            ET.SubElement(case, status)

    return build_report(root)


def record(statuses, version="1.0", **overrides):
    metadata = {
        "model": "max",
        "software_version": version,
        "sdk_version": "0.3.1",
        "profile": "strict",
        "suite_revision": "revision-1",
    }

    metadata.update(overrides)

    return make_record(
        make_report(statuses),
        **metadata,
    )


@pytest.mark.parametrize(
    ("before", "after", "outcome"),
    [
        ("passed", "passed", "unchanged"),
        ("passed", "failure", "regression"),
        ("passed", "error", "regression"),
        ("passed", "skipped", "regression"),
        ("failure", "passed", "improved"),
        ("error", "passed", "improved"),
        ("skipped", "passed", "improved"),
        ("failure", "failure", "candidate_failed"),
        ("error", "error", "candidate_failed"),
        ("skipped", "failure", "regression"),
        ("skipped", "error", "regression"),
        ("failure", "skipped", "changed_requires_review"),
        ("error", "skipped", "changed_requires_review"),
    ],
)
def test_individual_transitions(before, after, outcome):
    baseline = record({"test_anchor": "passed", "test_contract": before})

    candidate = record(
        {"test_anchor": "passed", "test_contract": after},
        version="2.0",
    )

    result = compare_records(baseline, candidate)

    assert result["outcome"] == outcome


def test_regression_not_hidden_by_improvement():
    baseline = record({"test_a": "passed", "test_b": "failure"})

    candidate = record(
        {"test_a": "failure", "test_b": "passed"},
        version="2.0",
    )

    result = compare_records(baseline, candidate)

    assert result["outcome"] == "regression"
    assert len(result["regressions"]) == 1
    assert len(result["improvements"]) == 1


def test_missing_test_detected():
    baseline = record({"test_a": "passed", "test_b": "passed"})

    candidate = record({"test_a": "passed"})

    result = compare_records(baseline, candidate)

    assert result["outcome"] == "incomplete_comparison"
    assert result["missing_tests"][0]["test"] == "test_b"


def test_added_test_detected():
    baseline = record({"test_a": "passed"})

    candidate = record({"test_a": "passed", "test_b": "passed"})

    result = compare_records(baseline, candidate)

    assert result["outcome"] == "incomplete_comparison"
    assert result["added_tests"][0]["test"] == "test_b"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("model", "mini"),
        ("profile", "standard"),
        ("sdk_version", "0.4.0"),
        ("suite_revision", "revision-2"),
    ],
)
def test_incompatible_comparison_dimensions(field, value):
    baseline = record({"test_a": "passed"})

    candidate = record(
        {"test_a": "passed"},
        **{field: value},
    )

    with pytest.raises(ValueError, match="dimension"):
        compare_records(baseline, candidate)


def test_untested_baseline_rejected():
    with pytest.raises(ValueError, match="Baseline"):
        compare_records(
            record({"test_a": "skipped"}),
            record({"test_a": "passed"}),
        )


def test_untested_candidate_rejected():
    with pytest.raises(ValueError, match="Candidate"):
        compare_records(
            record({"test_a": "passed"}),
            record({"test_a": "skipped"}),
        )


def test_invalid_summary_rejected():
    item = record({"test_a": "passed"})

    item["summary"]["passed"] = 20

    with pytest.raises(ValueError, match="summary"):
        validate_record(item)


def test_duplicate_test_rejected():
    item = record({"test_a": "passed"})

    item["results"].append(item["results"][0])

    with pytest.raises(ValueError, match="Duplicate"):
        validate_record(item)


def test_invalid_status_rejected():
    item = record({"test_a": "passed"})

    item["results"][0]["status"] = "unknown"

    with pytest.raises(ValueError, match="status"):
        validate_record(item)


def test_invalid_test_name_rejected():
    item = record({"test_a": "passed"})

    item["results"][0]["name"] = "unsafe|name"

    with pytest.raises(ValueError, match="name"):
        validate_record(item)


def test_inconsistent_outcome_rejected():
    item = record({"test_a": "passed"})

    item["outcome"] = "failed"

    with pytest.raises(ValueError, match="outcome"):
        validate_record(item)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("model", "unsupported"),
        ("profile", "unknown"),
        ("software_version", "bad|version"),
        ("sdk_version", ""),
        ("suite_revision", "invalid revision"),
    ],
)
def test_invalid_metadata(field, value):
    item = record({"test_a": "passed"})

    item[field] = value

    with pytest.raises(ValueError):
        validate_record(item)


def test_matrix_generation():
    matrix = render_matrix(
        [
            record({"test_a": "passed"}, version="1.0"),
            record(
                {"test_a": "passed", "test_b": "failure"},
                version="2.0",
            ),
        ]
    )

    assert "max | 1.0" in matrix
    assert "max | 2.0" in matrix
    assert "1/1 | passed" in matrix
    assert "1/2 | failed" in matrix
    assert "not a hardware certification" in matrix


def test_empty_matrix_rejected():
    with pytest.raises(ValueError, match="No compatibility"):
        render_matrix([])


def run_cli(*args):
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "conformance.compatibility",
            *map(str, args),
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_record(tmp_path):
    source = tmp_path / "report.json"
    target = tmp_path / "record.json"

    source.write_text(json.dumps(make_report({"test_a": "passed"})))

    result = run_cli(
        "record",
        source,
        "--model",
        "max",
        "--software-version",
        "1.0",
        "--sdk-version",
        "0.3.1",
        "--profile",
        "strict",
        "--suite-revision",
        "revision-1",
        "--output",
        target,
    )

    assert result.returncode == 0, result.stderr

    item = json.loads(target.read_text())

    assert item["outcome"] == "passed"


@pytest.mark.parametrize(
    ("status", "exit_code"),
    [
        ("passed", 0),
        ("failure", 1),
        ("error", 1),
        ("skipped", 1),
    ],
)
def test_cli_compare(tmp_path, status, exit_code):
    baseline = tmp_path / "baseline.json"
    candidate = tmp_path / "candidate.json"
    output = tmp_path / "comparison.json"

    baseline.write_text(
        json.dumps(record({"test_anchor": "passed", "test_a": "passed"}))
    )

    candidate.write_text(
        json.dumps(record({"test_anchor": "passed", "test_a": status}))
    )

    result = run_cli(
        "compare",
        baseline,
        candidate,
        "--output",
        output,
    )

    assert result.returncode == exit_code
    assert output.exists()


def test_cli_matrix(tmp_path):
    source = tmp_path / "record.json"
    target = tmp_path / "matrix.md"

    source.write_text(json.dumps(record({"test_a": "passed"})))

    result = run_cli(
        "matrix",
        source,
        "--output",
        target,
    )

    assert result.returncode == 0
    assert "Pironman compatibility matrix" in target.read_text()


def test_cli_invalid_input(tmp_path):
    result = run_cli(
        "matrix",
        tmp_path / "missing.json",
        "--output",
        tmp_path / "matrix.md",
    )

    assert result.returncode == 2


def test_cli_preserves_input(tmp_path):
    source = tmp_path / "record.json"

    source.write_text(json.dumps(record({"test_a": "passed"})))

    original = source.read_bytes()

    result = run_cli(
        "matrix",
        source,
        "--output",
        source,
    )

    assert result.returncode == 2
    assert source.read_bytes() == original
