"""Generate reduced JSON summaries from JUnit conformance reports."""

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import NotRequired, TypedDict

COUNTERS = ("tests", "failures", "errors", "skipped")


class TestResult(TypedDict):
    name: str
    status: str


class ExecutionMetadata(TypedDict):
    sdk_version: str
    profile: str
    expected_model: str | None


class ConformanceReport(TypedDict):
    schema_version: int
    suite: str
    read_only: bool
    outcome: str
    summary: dict[str, int]
    results: list[TestResult]
    execution: NotRequired[ExecutionMetadata]


def build_report(root: ET.Element) -> ConformanceReport:
    """Validate JUnit counters and classify individual test results."""
    if root.tag == "testsuite":
        suites = [root]
    elif root.tag == "testsuites":
        suites = root.findall("testsuite")
    else:
        raise ValueError("Unsupported JUnit root element")

    if not suites:
        raise ValueError("JUnit report contains no test suites")

    summary = dict.fromkeys(COUNTERS, 0)
    results: list[TestResult] = []

    for suite in suites:
        declared = {key: int(suite.get(key, "0")) for key in COUNTERS}

        if any(value < 0 for value in declared.values()):
            raise ValueError("Negative JUnit counter")

        observed = dict.fromkeys(COUNTERS, 0)

        for case in suite.findall("testcase"):
            name = case.get("name")

            if not name or not name.strip():
                raise ValueError("Test case has no name")

            markers = [
                candidate
                for candidate in ("failure", "error", "skipped")
                if case.find(candidate) is not None
            ]

            if len(markers) > 1:
                raise ValueError("Conflicting test outcomes")

            status = markers[0] if markers else "passed"

            observed["tests"] += 1

            if status != "passed":
                counter = {
                    "failure": "failures",
                    "error": "errors",
                    "skipped": "skipped",
                }[status]

                observed[counter] += 1

            results.append(
                {
                    "name": name,
                    "status": status,
                }
            )

        if declared != observed:
            raise ValueError("JUnit counters do not match test cases")

        for key in COUNTERS:
            summary[key] += observed[key]

    summary["passed"] = (
        summary["tests"] - summary["failures"] - summary["errors"] - summary["skipped"]
    )

    if summary["failures"] or summary["errors"]:
        outcome = "failed"
    elif summary["passed"] == 0:
        outcome = "not_tested"
    elif summary["skipped"]:
        outcome = "passed_with_skips"
    else:
        outcome = "passed"

    return {
        "schema_version": 1,
        "suite": "pironman-live-api-conformance",
        "read_only": True,
        "outcome": outcome,
        "summary": summary,
        "results": results,
    }


def main() -> None:
    """Validate and summarize a JUnit report."""
    parser = argparse.ArgumentParser()

    parser.add_argument("junit", type=Path)

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("conformance-report.json"),
    )

    args = parser.parse_args()

    try:
        if args.junit.resolve() == args.output.resolve():
            raise ValueError("Input and output must be different files")

        root = ET.parse(args.junit).getroot()
        output = build_report(root)

    except (ET.ParseError, OSError, ValueError):
        parser.exit(
            3,
            "ERROR: Invalid or unreadable conformance report\n",
        )

    text = json.dumps(output, indent=2)

    args.output.write_text(text + "\n")
    print(text)

    if output["outcome"] == "failed":
        raise SystemExit(1)

    if output["outcome"] == "not_tested":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
