"""Offline comparison of read-only write planning reports."""

import argparse
import json
import re
from pathlib import Path
from typing import TypedDict

from conformance.write_policy import WRITE_RULES, WriteRisk

STATUSES = frozenset({"eligible", "blocked", "excluded"})

PROFILES = frozenset({"write-safe", "write-full"})

LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,79}")


class PlanningRecord(TypedDict):
    """Validated planning evidence."""

    model: str
    vendor_version: str
    profile: str
    recovery_pending: bool
    statuses: dict[str, str]


class EndpointChange(TypedDict):
    """One endpoint eligibility change."""

    endpoint: str
    before: str
    after: str


class Comparison(TypedDict):
    """Versioned planning compatibility comparison."""

    schema_version: int
    operation: str
    evidence_scope: str
    model: str
    profile: str
    baseline_version: str
    candidate_version: str
    outcome: str
    regressions: list[EndpointChange]
    improvements: list[EndpointChange]
    other_changes: list[EndpointChange]
    unchanged: int
    blocked_endpoints: list[str]
    recovery_pending: bool
    live_write_validated: bool


def validate_plan(report: object) -> PlanningRecord:
    """Validate a complete schema-version-one planning report."""

    if not isinstance(report, dict):
        raise ValueError("Invalid planning report")

    if (
        type(report.get("schema_version")) is not int
        or report["schema_version"] != 1
        or report.get("operation") != "write-dry-run"
    ):
        raise ValueError("Unsupported planning schema")

    if (
        type(report.get("writes_performed")) is not int
        or report["writes_performed"] != 0
    ):
        raise ValueError("Expected read-only evidence")

    pending = report.get("recovery_pending")

    if type(pending) is not bool:
        raise ValueError("Invalid recovery status")

    model = report.get("model")
    vendor_version = report.get("vendor_version")
    profile = report.get("profile")

    for label in (model, vendor_version, profile):
        if not isinstance(label, str):
            raise ValueError("Invalid compatibility metadata")

        if LABEL.fullmatch(label) is None:
            raise ValueError("Invalid compatibility label")

    if not isinstance(model, str):
        raise ValueError("Invalid hardware model")

    if not isinstance(vendor_version, str):
        raise ValueError("Invalid vendor version")

    if not isinstance(profile, str) or profile not in PROFILES:
        raise ValueError("Unsupported planning profile")

    rows = report.get("endpoints")

    if not isinstance(rows, list):
        raise ValueError("Invalid endpoint results")

    statuses: dict[str, str] = {}

    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid endpoint result")

        endpoint = row.get("endpoint")
        status = row.get("status")
        risk = row.get("risk")

        if not isinstance(endpoint, str):
            raise ValueError("Invalid endpoint name")

        rule = WRITE_RULES.get(endpoint)

        if rule is None:
            raise ValueError("Unknown write endpoint")

        if endpoint in statuses:
            raise ValueError("Duplicate write endpoint")

        if not isinstance(status, str) or status not in STATUSES:
            raise ValueError("Invalid planning status")

        if risk != rule.risk.value:
            raise ValueError("Inconsistent endpoint risk")

        excluded = profile == "write-safe" and rule.risk is WriteRisk.SAME_VALUE_ONLY

        if excluded != (status == "excluded"):
            raise ValueError("Inconsistent profile exclusion")

        if pending and not excluded and status != "blocked":
            raise ValueError("Inconsistent recovery protection")

        statuses[endpoint] = status

    if set(statuses) != set(WRITE_RULES):
        raise ValueError("Incomplete write endpoint inventory")

    expected = {
        "total": len(statuses),
        "eligible": list(statuses.values()).count("eligible"),
        "blocked": list(statuses.values()).count("blocked"),
        "excluded": list(statuses.values()).count("excluded"),
    }

    summary = report.get("summary")

    if not isinstance(summary, dict) or set(summary) != set(expected):
        raise ValueError("Invalid planning summary")

    for key, value in expected.items():
        if type(summary[key]) is not int or summary[key] != value:
            raise ValueError("Inconsistent planning summary")

    outcome = "blocked" if pending or expected["blocked"] else "planned"

    if report.get("outcome") != outcome:
        raise ValueError("Inconsistent planning outcome")

    return {
        "model": model,
        "vendor_version": vendor_version,
        "profile": profile,
        "recovery_pending": pending,
        "statuses": statuses,
    }


def compare_plans(
    baseline: object,
    candidate: object,
) -> Comparison:
    """Compare matching hardware and planning profiles."""

    before = validate_plan(baseline)
    after = validate_plan(candidate)

    if before["model"] != after["model"]:
        raise ValueError("Hardware models differ")

    if before["profile"] != after["profile"]:
        raise ValueError("Planning profiles differ")

    regressions: list[EndpointChange] = []
    improvements: list[EndpointChange] = []
    other_changes: list[EndpointChange] = []
    unchanged = 0

    for endpoint in sorted(WRITE_RULES):
        previous = before["statuses"][endpoint]
        current = after["statuses"][endpoint]

        change: EndpointChange = {
            "endpoint": endpoint,
            "before": previous,
            "after": current,
        }

        if previous == current:
            unchanged += 1

        elif previous == "eligible":
            regressions.append(change)

        elif current == "eligible":
            improvements.append(change)

        else:
            other_changes.append(change)

    blocked = sorted(
        endpoint
        for endpoint, status in after["statuses"].items()
        if status == "blocked"
    )

    pending = before["recovery_pending"] or after["recovery_pending"]

    if pending:
        outcome = "recovery-requires-review"

    elif regressions:
        outcome = "regression"

    elif blocked:
        outcome = "candidate-blocked"

    elif other_changes:
        outcome = "changed-requires-review"

    elif improvements:
        outcome = "improved"

    else:
        outcome = "unchanged"

    return {
        "schema_version": 1,
        "operation": "write-planning-comparison",
        "evidence_scope": "dry-run-only",
        "model": before["model"],
        "profile": before["profile"],
        "baseline_version": before["vendor_version"],
        "candidate_version": after["vendor_version"],
        "outcome": outcome,
        "regressions": regressions,
        "improvements": improvements,
        "other_changes": other_changes,
        "unchanged": unchanged,
        "blocked_endpoints": blocked,
        "recovery_pending": pending,
        "live_write_validated": False,
    }


def main() -> int:
    """Compare two saved reports without contacting devices."""

    parser = argparse.ArgumentParser(
        prog="pironman-write-compatibility",
        description="Compare read-only write planning evidence",
    )

    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--output", type=Path, required=True)

    args = parser.parse_args()

    try:
        baseline = json.loads(args.baseline.read_text(encoding="utf-8"))

        candidate = json.loads(args.candidate.read_text(encoding="utf-8"))

        result = compare_plans(baseline, candidate)

        content = json.dumps(
            result,
            indent=2,
            allow_nan=False,
        )

        with args.output.open(
            "x",
            encoding="utf-8",
        ) as file:
            file.write(content + "\n")

        print(content)

    except (OSError, ValueError, TypeError):
        parser.exit(
            2,
            "ERROR: Invalid or incompatible planning reports\n",
        )

    return 0 if result["outcome"] in {"unchanged", "improved"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
