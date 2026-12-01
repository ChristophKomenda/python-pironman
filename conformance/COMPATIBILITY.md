# Pironman Vendor Compatibility & Regression Testing

**Know what changed before shipping a new API version.**

Compare Pironman REST API behavior across vendor
software releases using repeatable conformance reports.

Designed for hardware vendors, QA engineers,
integration maintainers and CI/CD workflows.

[SDK overview](../README.md) ·
[Conformance guide](README.md) ·
[Regression workflow](#regression-workflow) ·
[Interpret results](#interpret-results)

## What this solves

A new vendor software release can introduce an API
regression even when the total number of passing tests
remains unchanged.

The compatibility engine compares individual test
results rather than only aggregate pass counts.

It detects newly failing contracts, improvements,
missing tests and incompatible test configurations.

All comparison operations are offline.

## Workflow overview

```text
Current vendor software
        |
        v
Read-only conformance report
        |
        v
Baseline compatibility record
        |
        |  Repeat with candidate software
        v
Candidate compatibility record
        |
        v
Individual test comparison
        |
        +-- JSON regression report
        +-- Markdown compatibility matrix
        +-- CI exit status
```

## Before you begin

Install the toolkit:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install "python-pironman[conformance]==0.4.0"
```

For meaningful comparisons, keep these values
consistent between baseline and candidate:

| Dimension | Requirement |
| --- | --- |
| Hardware model | Same model |
| SDK version | Same version |
| Test profile | Same profile |
| Suite revision | Same revision |
| Vendor software version | Version being compared |

Use comparable hardware configurations.

Software version, hardware model and suite revision
labels are operator-supplied and are not independently
verified by the compatibility engine.

## Regression workflow

### 1. Define your test configuration

```bash
HOST="192.0.2.10"
MODEL="max"
SDK_VERSION="0.4.0"
SUITE_REVISION="v0.4.0"
BASELINE_VERSION="REPLACE-WITH-ACTUAL-VERSION"
```

Replace the example address and version with the
actual authorized hardware target and vendor version.

The suite revision label above refers to the unmodified
test suite distributed with python-pironman v0.4.0.

For modified or source-based suites, use an exact
revision identifier, such as a Git commit SHA.

### 2. Capture the baseline

```bash
pironman-conformance \
    --host "$HOST" \
    --model "$MODEL" \
    --strict \
    --output baseline-report.json
```

Create a compatibility record:

```bash
pironman-compatibility record baseline-report.json \
    --model "$MODEL" \
    --software-version "$BASELINE_VERSION" \
    --sdk-version "$SDK_VERSION" \
    --profile strict \
    --suite-revision "$SUITE_REVISION" \
    --output baseline.json
```

Review the report and approve the baseline before
using it as a release reference.

### 3. Validate the candidate software

Deploy the candidate vendor software to an
authorized test device using the vendor's
normal update procedure.

Use the same hardware model, SDK version, profile
and test suite revision.

```bash
CANDIDATE_VERSION="REPLACE-WITH-CANDIDATE-VERSION"

pironman-conformance \
    --host "$HOST" \
    --model "$MODEL" \
    --strict \
    --output candidate-report.json
```

Create the corresponding record:

```bash
pironman-compatibility record candidate-report.json \
    --model "$MODEL" \
    --software-version "$CANDIDATE_VERSION" \
    --sdk-version "$SDK_VERSION" \
    --profile strict \
    --suite-revision "$SUITE_REVISION" \
    --output candidate.json
```

A failed validation can still produce a report.

Review nonzero exit codes. Do not ignore execution
or reporting errors, and do not reuse stale files.

### 4. Compare individual test outcomes

```bash
pironman-compatibility compare \
    baseline.json \
    candidate.json \
    --output comparison.json
```

The comparison report lists:

- Regressions.
- Improvements.
- Missing tests.
- Added tests.
- Unresolved failures.
- Other changes requiring review.

## Interpret results

| Comparison outcome | Meaning |
| --- | --- |
| `unchanged` | No detected test outcome changes |
| `improved` | Improvements without a blocking outcome |
| `regression` | Previously passing checks now fail or skip, or previously skipped checks now fail |
| `incomplete_comparison` | Tests are missing or newly introduced |
| `candidate_failed` | Candidate failures remain |
| `changed_requires_review` | Other transitions require investigation |

Completely untested reports cannot be compared.

An unchanged or improved result is not proof of
universal compatibility. Optional tests may
remain skipped.

## Generate a compatibility matrix

```bash
pironman-compatibility matrix \
    baseline.json \
    candidate.json \
    --output compatibility-matrix.md
```

Example output:

| Hardware | Vendor version | SDK | Profile | Passed | Result |
| --- | --- | --- | --- | ---: | --- |
| max | example-a | 0.4.0 | strict | 13/13 | passed |
| max | example-b | 0.4.0 | strict | 12/13 | failed |

Illustrative data, not measured vendor release results.

Matrices can display independent validation records
across multiple hardware models and profiles.

Direct regression comparisons require matching
comparison dimensions.

## CI/CD integration

A suggested release validation workflow:

1. Store an approved baseline compatibility record.
2. Run candidate conformance on authorized test hardware.
3. Save the candidate report as a CI artifact.
4. Generate the candidate compatibility record.
5. Compare the candidate against the baseline.
6. Block or review releases with regressions.
7. Generate a Markdown compatibility matrix.
8. Approve a new baseline only after reviewing results.

Retain failed reports for investigation.

For strict release gates, require a fully passing
candidate report in addition to an acceptable
comparison outcome.

## Compatibility command exit codes

| Code | Meaning |
| --- | --- |
| 0 | Successful operation or acceptable comparison |
| 1 | Failed validation or comparison requiring review |
| 2 | Invalid input, incompatible comparison or file error |

Successful matrix generation does not establish
that every included compatibility record passed.

The compatibility toolkit does not access hardware
during record comparison or matrix generation.

## Limitations

This toolkit measures SDK-level API compatibility.

It does not establish measurement accuracy, physical
write behavior or universal hardware compatibility.

A passing report is not an official vendor certification.

Review reports and metadata before publishing them.

## Collaborate

Hardware vendors and integration maintainers are
welcome to contribute reproducible compatibility
results and API improvements.

[Report an issue](https://github.com/ChristophKomenda/python-pironman/issues) ·
[Contributing guidelines](../CONTRIBUTING.md) ·
[Release history](https://github.com/ChristophKomenda/python-pironman/releases)

Independently maintained and MIT licensed.
