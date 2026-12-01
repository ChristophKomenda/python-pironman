"""Regression tests for the conformance reporting contract."""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest

from conformance.report import build_report


def make_suite(statuses):
    """Build representative pytest-style JUnit XML."""
    suite = ET.Element(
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
            suite,
            "testcase",
            {"name": f"test_case_{index}"},
        )

        if status != "passed":
            ET.SubElement(case, status)

    return suite


@pytest.mark.parametrize(
    ("statuses", "expected"),
    [
        (["passed"], "passed"),
        (["passed", "passed"], "passed"),
        (["passed", "skipped"], "passed_with_skips"),
        (["skipped"], "not_tested"),
        ([], "not_tested"),
        (["failure"], "failed"),
        (["error"], "failed"),
        (["passed", "failure"], "failed"),
        (["passed", "error"], "failed"),
        (["failure", "skipped"], "failed"),
        (["error", "skipped"], "failed"),
    ],
)
def test_outcome_classification(statuses, expected):
    report = build_report(make_suite(statuses))

    assert report["outcome"] == expected
    assert report["read_only"] is True
    assert report["summary"]["tests"] == len(statuses)
    assert report["summary"]["passed"] == statuses.count("passed")
    assert report["summary"]["failures"] == statuses.count("failure")
    assert report["summary"]["errors"] == statuses.count("error")
    assert report["summary"]["skipped"] == statuses.count("skipped")


def test_multiple_suites():
    root = ET.Element("testsuites")

    root.append(make_suite(["passed", "passed"]))
    root.append(make_suite(["passed", "skipped"]))

    report = build_report(root)

    assert report["outcome"] == "passed_with_skips"
    assert report["summary"]["tests"] == 4
    assert report["summary"]["passed"] == 3
    assert len(report["results"]) == 4


def test_invalid_root():
    with pytest.raises(ValueError, match="Unsupported"):
        build_report(ET.Element("unknown"))


def test_missing_suites():
    with pytest.raises(ValueError, match="no test suites"):
        build_report(ET.Element("testsuites"))


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("tests", "-1"),
        ("failures", "-1"),
        ("errors", "-1"),
        ("skipped", "-1"),
    ],
)
def test_negative_counters(field, value):
    suite = make_suite(["passed"])
    suite.set(field, value)

    with pytest.raises(ValueError, match="Negative"):
        build_report(suite)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("tests", "2"),
        ("failures", "1"),
        ("errors", "1"),
        ("skipped", "1"),
    ],
)
def test_inconsistent_counters(field, value):
    suite = make_suite(["passed"])
    suite.set(field, value)

    with pytest.raises(ValueError, match="do not match"):
        build_report(suite)


def test_invalid_numeric_counter():
    suite = make_suite(["passed"])
    suite.set("tests", "invalid")

    with pytest.raises(ValueError):
        build_report(suite)


def test_missing_case_name():
    suite = make_suite(["passed"])

    suite.find("testcase").attrib.clear()

    with pytest.raises(ValueError, match="no name"):
        build_report(suite)


def test_conflicting_outcomes():
    suite = make_suite(["failure"])

    ET.SubElement(suite.find("testcase"), "skipped")

    with pytest.raises(ValueError, match="Conflicting"):
        build_report(suite)


def test_report_omits_sensitive_failure_context():
    suite = make_suite(["failure"])

    case = suite.find("testcase")
    failure = case.find("failure")

    secret = "192.0.2.25 aa:bb:cc:dd:ee:ff"

    failure.text = secret
    failure.set("message", secret)

    ET.SubElement(case, "system-out").text = secret
    ET.SubElement(case, "system-err").text = secret

    case.set("classname", secret)

    result = json.dumps(build_report(suite))

    assert secret not in result
    assert "192.0.2.25" not in result
    assert "aa:bb:cc:dd:ee:ff" not in result


@pytest.mark.parametrize(
    ("statuses", "exit_code"),
    [
        (["passed"], 0),
        (["passed", "skipped"], 0),
        (["failure"], 1),
        (["error"], 1),
        (["skipped"], 2),
        ([], 2),
    ],
)
def test_report_cli(tmp_path, statuses, exit_code):
    source = tmp_path / "report.xml"
    target = tmp_path / "report.json"

    ET.ElementTree(make_suite(statuses)).write(source)

    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "conformance.report",
            str(source),
            "--output",
            str(target),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert process.returncode == exit_code
    assert target.exists()

    result = json.loads(target.read_text())

    assert result == build_report(make_suite(statuses))


def test_malformed_xml_cli(tmp_path):
    source = tmp_path / "invalid.xml"
    target = tmp_path / "report.json"

    source.write_text("<broken")

    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "conformance.report",
            str(source),
            "--output",
            str(target),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert process.returncode == 3
    assert not target.exists()


def test_missing_file_cli(tmp_path):
    target = tmp_path / "report.json"

    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "conformance.report",
            str(tmp_path / "missing.xml"),
            "--output",
            str(target),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert process.returncode == 3
    assert not target.exists()


def test_cli_cannot_overwrite_input(tmp_path):
    source = tmp_path / "report.xml"

    ET.ElementTree(make_suite(["passed"])).write(source)

    original = source.read_bytes()

    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "conformance.report",
            str(source),
            "--output",
            str(source),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert process.returncode == 3
    assert source.read_bytes() == original
