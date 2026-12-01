# Vendor Compatibility Matrix

Compare Pironman REST API conformance results across
vendor software releases using reproducible test records.

All comparison operations are offline.
No hardware requests or configuration changes occur.

## 1. Create a compatibility record

Generate a reduced JSON report using the existing
live conformance suite.

Attach the tested hardware and software metadata:

```bash
python -m conformance.compatibility record \
    conformance-report.json \
    --model max \
    --software-version EXAMPLE-VERSION \
    --sdk-version 0.3.1 \
    --profile strict \
    --suite-revision "$(git rev-parse HEAD)" \
    --output baseline.json
```

Replace EXAMPLE-VERSION with the actual tested
SunFounder software version.

Version labels and hardware metadata are supplied
by the operator and are not independently verified.

## 2. Test a new vendor software version

Run the same suite, SDK version and compatibility
profile against the candidate vendor software.

Create a second compatibility record with the
candidate software version.

Do not change the test suite revision between
baseline and candidate validation.

## 3. Detect regressions

```bash
python -m conformance.compatibility compare \
    baseline.json \
    candidate.json \
    --output comparison.json
```

The comparison detects:

- Previously passing tests that now fail or skip.
- Newly failing tests that were previously skipped.
- Previously failing or skipped tests that now pass.
- Missing and newly introduced tests.
- Persistent candidate failures.
- Other changes requiring manual review.

Comparisons require matching hardware model,
SDK version, compatibility profile and suite revision.

Completely untested reports cannot be compared.

## 4. Generate a compatibility matrix

```bash
python -m conformance.compatibility matrix \
    baseline.json \
    candidate.json \
    --output compatibility-matrix.md
```

A matrix can contain multiple hardware models
and test profiles.

Unlike direct comparisons, a matrix is intended
for displaying independent validation results.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Successful operation or acceptable comparison |
| 1 | Failed validation or comparison requiring review |
| 2 | Invalid input, incompatible comparison or file error |

An unchanged comparison does not imply full hardware
compatibility when optional tests remain skipped.

A passing matrix-generation command does not mean
all included hardware records passed.

## CI integration

Store compatibility records as CI artifacts.
Compare the candidate report against the approved
baseline before releasing new vendor software.

Only use authorized hardware targets when generating
the underlying live conformance reports.

Review reports before publishing them.

This independently maintained toolkit does not
constitute official SunFounder certification.
