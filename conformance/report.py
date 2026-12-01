"""Convert JUnit conformance results into a redacted JSON summary."""

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path


def main():
    """Summarize conformance results without hardware identifiers."""
    parser = argparse.ArgumentParser()

    parser.add_argument("junit", type=Path)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("conformance-report.json"),
    )

    args = parser.parse_args()

    root = ET.parse(args.junit).getroot()

    suites = [root] if root.tag == "testsuite" else root.findall("testsuite")

    summary = {
        key: sum(int(suite.get(key, 0)) for suite in suites)
        for key in ("tests", "failures", "errors", "skipped")
    }

    summary["passed"] = (
        summary["tests"] - summary["failures"] - summary["errors"] - summary["skipped"]
    )

    results = []

    for case in root.iter("testcase"):
        status = "passed"

        for candidate in ("failure", "error", "skipped"):
            if case.find(candidate) is not None:
                status = candidate
                break

        results.append(
            {
                "name": case.get("name"),
                "status": status,
            }
        )

    if summary["failures"] or summary["errors"]:
        outcome = "failed"
    elif summary["passed"] == 0:
        outcome = "not_tested"
    elif summary["skipped"]:
        outcome = "passed_with_skips"
    else:
        outcome = "passed"

    output = {
        "schema_version": 1,
        "suite": "pironman-live-api-conformance",
        "read_only": True,
        "outcome": outcome,
        "summary": summary,
        "results": results,
    }

    text = json.dumps(output, indent=2)

    args.output.write_text(text + "\n")
    print(text)

    if outcome == "failed":
        raise SystemExit(1)

    if outcome == "not_tested":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
