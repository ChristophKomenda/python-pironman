"""Compare Pironman conformance reports without accessing hardware."""

import argparse
import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Literal, TypedDict, cast

from .report import TestResult

STATUSES = {"passed", "failure", "error", "skipped"}
MODELS = {"base", "mini", "max", "pro_max"}
PROFILES = {"standard", "strict"}

LABEL_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,79}")
TEST_PATTERN = re.compile(r"test_[A-Za-z0-9_]+")


class CompatibilityRecord(TypedDict):
    schema_version: int
    kind: str
    model: str
    software_version: str
    sdk_version: str
    profile: str
    suite_revision: str
    outcome: str
    summary: dict[str, int]
    results: list[TestResult]


class TestChange(TypedDict):
    test: str
    before: str | None
    after: str | None


class CompatibilityComparison(TypedDict):
    schema_version: int
    kind: str
    model: str
    profile: str
    sdk_version: str
    suite_revision: str
    baseline_version: str
    candidate_version: str
    outcome: str
    baseline_summary: dict[str, int]
    candidate_summary: dict[str, int]
    regressions: list[TestChange]
    improvements: list[TestChange]
    missing_tests: list[TestChange]
    added_tests: list[TestChange]
    unresolved_failures: list[TestChange]
    other_changes: list[TestChange]


def validate_report(report: object) -> dict[str, str]:
    """Validate the reduced JSON reporting contract."""
    if not isinstance(report, dict):
        raise ValueError("Expected report object")

    if type(report.get("schema_version")) is not int:
        raise ValueError("Invalid report schema version")

    if report["schema_version"] != 1:
        raise ValueError("Unsupported report schema version")

    if report.get("suite") != "pironman-live-api-conformance":
        raise ValueError("Unexpected report suite")

    if report.get("read_only") is not True:
        raise ValueError("Expected read-only conformance report")

    results = report.get("results")

    if not isinstance(results, list):
        raise ValueError("Invalid test results")

    tests: dict[str, str] = {}

    for result in results:
        if not isinstance(result, dict):
            raise ValueError("Invalid test result")

        name = result.get("name")
        status = result.get("status")

        if not isinstance(name, str) or not TEST_PATTERN.fullmatch(name):
            raise ValueError("Invalid test name")

        if not isinstance(status, str) or status not in STATUSES:
            raise ValueError("Invalid test status")

        if name in tests:
            raise ValueError("Duplicate test name")

        tests[name] = status

    observed = {
        "tests": len(tests),
        "passed": list(tests.values()).count("passed"),
        "failures": list(tests.values()).count("failure"),
        "errors": list(tests.values()).count("error"),
        "skipped": list(tests.values()).count("skipped"),
    }

    summary = report.get("summary")

    if not isinstance(summary, dict):
        raise ValueError("Invalid report summary")

    for key, value in observed.items():
        if type(summary.get(key)) is not int:
            raise ValueError("Invalid summary counter")

        if summary[key] != value:
            raise ValueError("Inconsistent report summary")

    if observed["failures"] or observed["errors"]:
        outcome = "failed"
    elif not observed["passed"]:
        outcome = "not_tested"
    elif observed["skipped"]:
        outcome = "passed_with_skips"
    else:
        outcome = "passed"

    if report.get("outcome") != outcome:
        raise ValueError("Inconsistent report outcome")

    return tests


def make_record(
    report: object,
    *,
    model: object,
    software_version: object,
    sdk_version: object,
    profile: object,
    suite_revision: object,
) -> CompatibilityRecord:
    """Attach explicit comparison metadata to a validated report."""
    tests = validate_report(report)
    report = cast(dict[str, object], report)

    if not isinstance(model, str) or model not in MODELS:
        raise ValueError("Unsupported hardware model")

    if not isinstance(profile, str) or profile not in PROFILES:
        raise ValueError("Unsupported compatibility profile")

    for value in (software_version, sdk_version, suite_revision):
        if not isinstance(value, str) or not LABEL_PATTERN.fullmatch(value):
            raise ValueError("Invalid version or revision label")

    return {
        "schema_version": 1,
        "kind": "pironman-compatibility-record",
        "model": model,
        "software_version": cast(str, software_version),
        "sdk_version": cast(str, sdk_version),
        "profile": profile,
        "suite_revision": cast(str, suite_revision),
        "outcome": cast(str, report["outcome"]),
        "summary": {
            key: cast(dict[str, int], report["summary"])[key]
            for key in ("tests", "passed", "failures", "errors", "skipped")
        },
        "results": [
            {"name": name, "status": status} for name, status in sorted(tests.items())
        ],
    }


def validate_record(record: object) -> CompatibilityRecord:
    """Validate compatibility metadata and test results."""
    if not isinstance(record, dict):
        raise ValueError("Expected compatibility record")

    if (
        type(record.get("schema_version")) is not int
        or record["schema_version"] != 1
        or record.get("kind") != "pironman-compatibility-record"
    ):
        raise ValueError("Unsupported compatibility record")

    report = {
        "schema_version": 1,
        "suite": "pironman-live-api-conformance",
        "read_only": True,
        "outcome": record.get("outcome"),
        "summary": record.get("summary"),
        "results": record.get("results"),
    }

    return make_record(
        report,
        model=record.get("model"),
        software_version=record.get("software_version"),
        sdk_version=record.get("sdk_version"),
        profile=record.get("profile"),
        suite_revision=record.get("suite_revision"),
    )


def compare_records(baseline: object, candidate: object) -> CompatibilityComparison:
    """Detect compatibility changes using matching test identities."""
    before_record = validate_record(baseline)
    after_record = validate_record(candidate)

    dimensions: tuple[
        Literal["model", "profile", "sdk_version", "suite_revision"], ...
    ] = (
        "model",
        "profile",
        "sdk_version",
        "suite_revision",
    )

    for field in dimensions:
        if before_record[field] != after_record[field]:
            raise ValueError(f"Incompatible comparison dimension: {field}")

    if before_record["outcome"] == "not_tested":
        raise ValueError("Baseline was not tested")

    if after_record["outcome"] == "not_tested":
        raise ValueError("Candidate was not tested")

    before = {item["name"]: item["status"] for item in before_record["results"]}

    after = {item["name"]: item["status"] for item in after_record["results"]}

    regressions: list[TestChange] = []
    improvements: list[TestChange] = []
    missing: list[TestChange] = []
    added: list[TestChange] = []
    unresolved: list[TestChange] = []
    other_changes: list[TestChange] = []

    for name in sorted(before.keys() | after.keys()):
        previous = before.get(name)
        current = after.get(name)

        change: TestChange = {
            "test": name,
            "before": previous,
            "after": current,
        }

        if current is None:
            missing.append(change)

        elif previous is None:
            added.append(change)

        elif previous == "passed" and current != "passed":
            regressions.append(change)

        elif previous == "skipped" and current in {"failure", "error"}:
            regressions.append(change)

        elif current == "passed" and previous != "passed":
            improvements.append(change)

        elif current != previous:
            other_changes.append(change)

        if current in {"failure", "error"}:
            unresolved.append(change)

    if regressions:
        outcome = "regression"

    elif missing or added:
        outcome = "incomplete_comparison"

    elif unresolved:
        outcome = "candidate_failed"

    elif other_changes:
        outcome = "changed_requires_review"

    elif improvements:
        outcome = "improved"

    else:
        outcome = "unchanged"

    return {
        "schema_version": 1,
        "kind": "pironman-compatibility-comparison",
        "model": before_record["model"],
        "profile": before_record["profile"],
        "sdk_version": before_record["sdk_version"],
        "suite_revision": before_record["suite_revision"],
        "baseline_version": before_record["software_version"],
        "candidate_version": after_record["software_version"],
        "outcome": outcome,
        "baseline_summary": before_record["summary"],
        "candidate_summary": after_record["summary"],
        "regressions": regressions,
        "improvements": improvements,
        "missing_tests": missing,
        "added_tests": added,
        "unresolved_failures": unresolved,
        "other_changes": other_changes,
    }


def render_matrix(records: Sequence[object]) -> str:
    """Render validated records as a Markdown compatibility matrix."""
    if not records:
        raise ValueError("No compatibility records supplied")

    validated = [validate_record(record) for record in records]

    lines = [
        "# Pironman compatibility matrix",
        "",
        "| Hardware | Software | SDK | Profile | Revision | Passed | Result |",
        "| --- | --- | --- | --- | --- | ---: | --- |",
    ]

    for record in sorted(
        validated,
        key=lambda item: (
            item["model"],
            item["software_version"],
            item["profile"],
            item["sdk_version"],
            item["suite_revision"],
        ),
    ):
        summary = record["summary"]

        fields = [
            record["model"],
            record["software_version"],
            record["sdk_version"],
            record["profile"],
            record["suite_revision"],
            f"{summary['passed']}/{summary['tests']}",
            record["outcome"],
        ]

        lines.append("| " + " | ".join(fields) + " |")

    lines.extend(
        [
            "",
            "Results apply only to the tested configurations.",
            "Version and hardware labels are operator-supplied.",
            "This is not a hardware certification.",
            "",
        ]
    )

    return "\n".join(lines)


def load_json(path: str | Path) -> object:
    """Load a JSON report."""
    return json.loads(Path(path).read_text())


def write_output(
    path: str | Path,
    content: str,
    inputs: Sequence[str | Path],
) -> None:
    """Prevent accidentally overwriting source reports."""
    target = Path(path)

    if any(target.resolve() == Path(item).resolve() for item in inputs):
        raise ValueError("Output must not overwrite an input report")

    target.write_text(content)
    print(content)


def main() -> None:
    """Run the offline compatibility toolkit."""
    parser = argparse.ArgumentParser()

    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    record = commands.add_parser("record")
    record.add_argument("report", type=Path)
    record.add_argument("--model", choices=sorted(MODELS), required=True)
    record.add_argument("--software-version", required=True)
    record.add_argument("--sdk-version", required=True)
    record.add_argument("--profile", choices=sorted(PROFILES), required=True)
    record.add_argument("--suite-revision", required=True)
    record.add_argument("--output", type=Path, required=True)

    compare = commands.add_parser("compare")
    compare.add_argument("baseline", type=Path)
    compare.add_argument("candidate", type=Path)
    compare.add_argument("--output", type=Path, required=True)

    matrix = commands.add_parser("matrix")
    matrix.add_argument("records", nargs="+", type=Path)
    matrix.add_argument("--output", type=Path, required=True)

    args = parser.parse_args()
    exit_code = 0
    result: CompatibilityRecord | CompatibilityComparison | str

    try:
        if args.command == "record":
            result = make_record(
                load_json(args.report),
                model=args.model,
                software_version=args.software_version,
                sdk_version=args.sdk_version,
                profile=args.profile,
                suite_revision=args.suite_revision,
            )

            write_output(
                args.output,
                json.dumps(result, indent=2) + "\n",
                [args.report],
            )

            if result["outcome"] in {"failed", "not_tested"}:
                exit_code = 1

        elif args.command == "compare":
            result = compare_records(
                load_json(args.baseline),
                load_json(args.candidate),
            )

            write_output(
                args.output,
                json.dumps(result, indent=2) + "\n",
                [args.baseline, args.candidate],
            )

            if result["outcome"] not in {"unchanged", "improved"}:
                exit_code = 1

        else:
            result = render_matrix([load_json(path) for path in args.records])

            write_output(
                args.output,
                result,
                args.records,
            )

    except (OSError, ValueError, TypeError):
        parser.exit(
            2,
            "ERROR: Invalid or incompatible compatibility input\n",
        )

    raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
