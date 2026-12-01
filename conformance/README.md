# Pironman Live API Conformance Suite

**Validate the real Pironman REST API before shipping
new software or integration releases.**

An independent, read-only compatibility test suite
built on the python-pironman SDK.

## Who is it for?

- SunFounder and vendor API developers.
- Home Assistant integration maintainers.
- Hardware testers.
- Python SDK consumers.
- Local infrastructure and IoT developers.

## Safety

The suite only uses read-only SDK methods.

It does not change:

- Fan modes.
- RGB settings.
- OLED configuration.
- System power state.
- Network configuration.

An explicit target host is required.
No automatic network scanning is performed.

Use only devices you own or are authorized to test.

## Installation

Clone the SDK repository and install its development
dependencies using Python 3.12 or newer:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
```

## Installable CLI

The conformance toolkit can be installed using the
optional conformance dependency group.

For source development:

```bash
python -m pip install -e ".[conformance]"
```

Starting with the planned v0.4.0 release:

```bash
python -m pip install "python-pironman[conformance]"
```

Validate a physical device:

```bash
pironman-conformance \
    --host 192.0.2.10 \
    --model max \
    --strict \
    --output device-report.json
```

Convert existing JUnit reports:

```bash
pironman-report results.xml --output report.json
```

Compare vendor compatibility records:

```bash
pironman-compatibility compare baseline.json candidate.json \
    --output comparison.json
```

The live command requires an explicit hardware target.
It performs read-only requests and uses the same
13 conformance tests as the repository-based workflow.

The output includes the SDK version, selected profile
and expected model. Existing report files are preserved.

Exit codes:

| Code | Meaning |
| --- | --- |
| 0 | Passed or passed with optional skips |
| 1 | Failed conformance validation |
| 2 | Invalid arguments or no successful tests |
| 3 | Execution or reporting error |

No raw API payloads are exported by the live command.

The optional conformance dependencies are not installed
for normal SDK consumers.

## Quick start

Run against a real Pironman device:

```bash
pytest conformance/ \
    --pironman-host 192.0.2.10 \
    --pironman-model max \
    -v
```

Replace the example address with your actual device.

## Compatibility profiles

### Standard profile

The default profile validates required read endpoints.

Unavailable optional capabilities or identity
information may be reported as skipped.

Unexpected API and transport failures fail the test.

### Strict profile

Use strict mode to require recognized model metadata,
software version, peripheral metadata and a valid
Ethernet identity candidate.

```bash
pytest conformance/ \
    --pironman-host 192.0.2.10 \
    --pironman-model max \
    --pironman-strict \
    -v
```

Strict mode is a specific validation profile,
not a universal compatibility requirement.

Older vendor software may not expose all optional
metadata required by the strict profile.

## Reporting

Generate a standard JUnit XML report:

```bash
pytest conformance/ \
    --pironman-host 192.0.2.10 \
    --junitxml=conformance-junit.xml
```

Create a reduced JSON report:

```bash
python -m conformance.report \
    conformance-junit.xml \
    --output conformance-report.json
```

The reduced JSON report contains test names,
outcomes and counts without raw API payloads.

Review JUnit reports and console output before
sharing. They can contain sensitive failure context.

An entirely skipped test suite is not a successful
hardware validation.

## Validation scope

| Area | Coverage |
| --- | --- |
| Device metadata | Read contract |
| Model recognition | SDK detection |
| Measurements | Response structure |
| Configuration | Read-only access |
| Capabilities | Explicit and unknown semantics |
| Network endpoint | Optional availability |
| Ethernet identity | Normalization and short-term consistency |
| Repeated reads | Basic polling |
| Concurrent reads | Concurrent access |
| Reporting | JUnit and reduced JSON |

## Physical hardware validation

Validated on December 1, 2026 using two independent
physical Pironman 5 Max devices.

| Validation | Primary | Secondary |
| --- | --- | --- |
| Compatibility profile | Strict | Strict |
| Live API tests | 13/13 | 13/13 |
| Failures | 0 | 0 |
| Skipped tests | 0 | 0 |
| Hardware writes | None | None |
| Result | PASS | PASS |

**Combined result: 26/26 successful live API tests.**

Validated source commit: `1eb64b2537a638d50c657d79b903f67357db3cbd`.

The validation includes metadata, measurements,
configuration, capabilities, Ethernet identity,
repeatability and concurrent read operations.

These results establish SDK-level API compatibility
for the tested devices and software configuration.
They do not constitute universal hardware certification.

## Testing the conformance tool

The conformance infrastructure has a separate automated
regression suite. No physical hardware is required.

```bash
python -m pytest tool_tests/ -v
```

The automated tool tests cover:

- Valid, failed, skipped and incomplete test reports.
- Rejection of malformed or inconsistent JUnit reports.
- Standard and strict compatibility profiles.
- Optional API endpoints and unexpected server errors.
- Invalid metadata and unstable Ethernet identities.
- Read-only request verification against a local test server.
- Omission of raw failure messages and captured output
  from reduced JSON reports.

Report command exit codes:

| Code | Meaning |
| --- | --- |
| 0 | Passed or passed with skips |
| 1 | Failed hardware validation |
| 2 | No tests successfully executed |
| 3 | Invalid or unreadable input report |

Only share reduced reports generated from this suite's
trusted test names. Arbitrary external JUnit test names
may themselves contain sensitive information.

These tests run in GitHub CI and release validation.
They are separate from SDK statement coverage.

## Vendor compatibility and regression detection

Compare live API conformance reports across vendor
software versions using the offline compatibility toolkit.

- Explicit hardware and software metadata.
- Individual API contract regression detection.
- Comparison safety across matching test profiles.
- Machine-readable JSON comparisons.
- Markdown compatibility matrices.

See the [Vendor Compatibility Matrix guide](COMPATIBILITY.md).

## Limitations

This suite tests compatibility through the public
python-pironman SDK.

It is not a complete vendor API certification,
raw HTTP schema validator or stress test.

It does not validate measurement accuracy,
physical hardware controls or permanent identity
across firmware upgrades.

The test suite is independently maintained.
It is not an official SunFounder certification.

## Vendor collaboration

Hardware and API developers are welcome to use
and contribute to this suite under the MIT license.

Compatibility reports can help identify regressions
before new API or integration releases.
