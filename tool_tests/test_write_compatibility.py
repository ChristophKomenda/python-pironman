"""Offline write planning compatibility tests."""

from copy import deepcopy

import pytest

from conformance.write_compatibility import (
    compare_plans,
    validate_plan,
)
from conformance.write_planning import PlanReport
from conformance.write_policy import WRITE_RULES


def make_report(
    version: str = "1.3.21",
    blocked: tuple[str, ...] = (),
    profile: str = "write-full",
) -> PlanReport:
    rows = []

    for endpoint, rule in WRITE_RULES.items():
        if endpoint == "set-fan-mode" and profile == "write-safe":
            status = "excluded"

        elif endpoint in blocked:
            status = "blocked"

        else:
            status = "eligible"

        rows.append(
            {
                "endpoint": endpoint,
                "risk": rule.risk.value,
                "status": status,
                "reason": "synthetic-test",
            }
        )

    return {
        "schema_version": 1,
        "operation": "write-dry-run",
        "model": "max",
        "vendor_version": version,
        "profile": profile,
        "outcome": "blocked" if blocked else "planned",
        "writes_performed": 0,
        "recovery_pending": False,
        "summary": {
            "total": len(rows),
            "eligible": sum(row["status"] == "eligible" for row in rows),
            "blocked": sum(row["status"] == "blocked" for row in rows),
            "excluded": sum(row["status"] == "excluded" for row in rows),
        },
        "endpoints": rows,
    }


def test_unchanged() -> None:
    result = compare_plans(
        make_report(),
        make_report("1.3.22"),
    )

    assert result["outcome"] == "unchanged"
    assert result["unchanged"] == 11
    assert result["evidence_scope"] == "dry-run-only"
    assert result["live_write_validated"] is False


def test_regression() -> None:
    result = compare_plans(
        make_report(),
        make_report(
            "1.3.22",
            ("set-rgb-brightness",),
        ),
    )

    assert result["outcome"] == "regression"
    assert len(result["regressions"]) == 1
    assert result["regressions"][0]["endpoint"] == ("set-rgb-brightness")
    assert result["unchanged"] == 10


def test_improvement() -> None:
    result = compare_plans(
        make_report(
            blocked=("set-rgb-brightness",),
        ),
        make_report("1.3.22"),
    )

    assert result["outcome"] == "improved"
    assert len(result["improvements"]) == 1


def test_persistent_blocked_endpoint() -> None:
    report = make_report(
        blocked=("set-rgb-brightness",),
    )

    result = compare_plans(report, report)

    assert result["outcome"] == "candidate-blocked"


def test_safe_profile() -> None:
    report = make_report(profile="write-safe")

    record = validate_plan(report)

    assert record["statuses"]["set-fan-mode"] == "excluded"


def test_different_profiles_rejected() -> None:
    with pytest.raises(ValueError):
        compare_plans(
            make_report(),
            make_report(profile="write-safe"),
        )


def test_different_hardware_rejected() -> None:
    candidate = make_report()
    candidate["model"] = "ultra"

    with pytest.raises(ValueError):
        compare_plans(make_report(), candidate)


def test_duplicate_endpoint_rejected() -> None:
    report = make_report()

    report["endpoints"].append(deepcopy(report["endpoints"][0]))

    with pytest.raises(ValueError):
        validate_plan(report)


def test_missing_endpoint_rejected() -> None:
    report = make_report()
    report["endpoints"].pop()

    with pytest.raises(ValueError):
        validate_plan(report)


def test_inconsistent_summary_rejected() -> None:
    report = make_report()
    report["summary"]["eligible"] = 99

    with pytest.raises(ValueError):
        validate_plan(report)


def test_wrong_operation_rejected() -> None:
    report = make_report()
    report["operation"] = "live-write"

    with pytest.raises(ValueError):
        validate_plan(report)


def test_nonzero_writes_rejected() -> None:
    report = make_report()
    report["writes_performed"] = 1

    with pytest.raises(ValueError):
        validate_plan(report)


def test_recovery_pending() -> None:
    candidate = make_report(
        blocked=tuple(WRITE_RULES),
    )

    candidate["recovery_pending"] = True

    result = compare_plans(
        make_report(),
        candidate,
    )

    assert result["outcome"] == "recovery-requires-review"
    assert result["recovery_pending"] is True


def test_inconsistent_recovery_rejected() -> None:
    report = make_report()
    report["recovery_pending"] = True

    with pytest.raises(ValueError):
        validate_plan(report)
