# Pironman Live API Conformance Toolkit

**Validate real hardware APIs. Catch regressions.
Release with greater confidence.**

An independent, read-only API testing toolkit for
SunFounder Pironman hardware, powered by python-pironman.

[SDK overview](../README.md) ·
[Quick start](#quick-start) ·
[Compatibility profiles](#compatibility-profiles) ·
[Troubleshooting](#troubleshooting) ·
[Vendor compatibility guide](COMPATIBILITY.md)

## At a glance

| Capability | Benefit |
| --- | --- |
| 13 live API tests | Reproducible device validation |
| Standard and strict profiles | Flexible compatibility checks |
| Read-only requests | Preserve hardware configuration |
| Reduced JSON reports | Machine-readable results |
| Compatibility comparison | Detect software regressions |
| Optional PyPI installation | No repository checkout needed |

Version 0.4.0 was validated using the published PyPI
package on two physical Pironman 5 Max devices.

All 26 strict-profile live test executions passed.

[View release evidence](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.4.0)

## Quick start

### 1. Prepare your environment

You need:

- Python 3.12 or newer.
- An authorized Pironman device.
- Running SunFounder Pironman software.
- Network access to the REST API, normally port 34001.

### 2. Install

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install "python-pironman[conformance]==0.4.0"
```

Verify the installed version:

```bash
pironman-conformance --version
```

### 3. Validate a device

```bash
pironman-conformance \
    --host 192.0.2.10 \
    --output device-report.json
```

Replace the example address with your actual device.

Use the default standard profile when investigating
an older or unfamiliar vendor software version.

### 4. Run strict validation

```bash
pironman-conformance \
    --host 192.0.2.10 \
    --model max \
    --strict \
    --output strict-report.json
```

Adjust the model to match the tested hardware.

The strict profile requires additional identity,
capability and software metadata.

Use a new report filename for each validation.
The live CLI does not overwrite existing reports.

## Available commands

| Command | Purpose |
| --- | --- |
| `pironman-conformance --help` | Discover live test options |
| `pironman-report --help` | Convert JUnit reports |
| `pironman-compatibility --help` | Record and compare compatibility |

## Safety and privacy

The live suite only performs GET requests.

It does not modify fan, RGB, OLED, network or
system power settings.

An explicit target host is required.
There is no automatic network discovery.

Use only devices you own or are authorized to test.

Reduced JSON reports omit raw API payloads.
Review all reports before publishing them.

## Compatibility profiles

| Validation | Standard | Strict |
| --- | --- | --- |
| Required read endpoints | Required | Required |
| Optional network metadata | May skip | Required |
| Recognized model | Required if specified | Required |
| Software version | Optional | Required |
| Peripheral metadata | May skip | Required |
| Valid Ethernet identity candidate | May skip | Required |
| Unexpected API failures | Fail | Fail |

Start with the standard profile for compatibility
investigations.

Use the strict profile for controlled release
validation where the required metadata is expected.

A strict-profile failure does not automatically mean
the hardware itself is defective.

Older vendor software may lack optional API features.

## Understand your result

| Outcome | Meaning |
| --- | --- |
| `passed` | All executed checks passed without skips |
| `passed_with_skips` | Available checks passed; some were skipped |
| `failed` | One or more checks failed or errored |
| `not_tested` | No successful tests were executed |

### Live CLI exit codes

| Code | Meaning |
| --- | --- |
| 0 | Passed or passed with optional skips |
| 1 | Failed conformance validation |
| 2 | Invalid arguments or no successful tests |
| 3 | Execution or reporting error |

For release gates that require complete validation,
check that the JSON outcome is `passed` and that no
tests were skipped.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Connection failure | Device address, network access and running vendor service |
| HTTP error | REST API availability and vendor software version |
| Unexpected model | Expected model argument and reported device metadata |
| Missing peripheral metadata | Vendor software support; try the standard profile |
| Invalid Ethernet identity | Availability of a valid globally administered unicast Ethernet MAC |
| Report already exists | Choose a new output filename |
| Missing optional dependencies | Install the `[conformance]` extra |
| Command not found | Activate the Python virtual environment |

Inspect available command options using
`pironman-conformance --help`.

## Source-based testing

Developers working from a repository checkout can
run the same live suite directly through pytest.

```bash
git clone https://github.com/ChristophKomenda/python-pironman.git
cd python-pironman
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test,conformance]"
```

Run the standard profile:

```bash
python -m pytest conformance/ \
    --pironman-host 192.0.2.10 \
    --pironman-model max \
    -v
```

Add `--pironman-strict` for strict validation.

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

Initial validated source commit: `1eb64b2537a638d50c657d79b903f67357db3cbd`.

Final v0.4.0 production validation was repeated using the published PyPI wheel.

Release commit: `5c4ce9f9ae9eb1a2fd0605fb5240f2b926c651d6`.

See the [published release](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.4.0).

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
