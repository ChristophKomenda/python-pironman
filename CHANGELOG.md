# Changelog

## v0.7.0 — API Contract & Endpoint Coverage

**Know what is tested. Detect contract violations.
Release with confidence.**

### Added

- Documented inventory of all 15 implemented SDK endpoints.
- Automated inventory verification against SDK source routes.
- Explicit mapping of existing live conformance tests.
- Metadata and numeric payload contract validation.
- Forward-compatible handling of unknown payload fields.
- Independent inventory and contract coverage gates.
- Machine-readable CI coverage and test evidence.

### Verified release evidence

| Validation | Result |
| --- | ---: |
| SDK statement coverage | 100% |
| SDK branch coverage | 100% |
| Inventory and contract combined coverage | 100% |
| Additional automated tests | 31 passed |
| Physical conformance | 26/26 passed |
| Physical devices | Two Pironman 5 Max |
| Published PyPI package validation | Passed |

### Compatibility and safety

- Existing SDK API and runtime dependencies preserved.
- Existing 13-test read-only conformance suite retained.
- Python 3.12 or newer remains required.
- No automatic hardware writes.
- Write endpoints are inventoried, not exercised by the live suite.
- No complete manufacturer API coverage is claimed.
- Additional hardware models still require physical testing.
- Home Assistant dependency updates remain separate.

### Distribution

- [GitHub release](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.7.0)
- [PyPI package](https://pypi.org/project/python-pironman/0.7.0/)

### Pull requests

- #32 — SDK endpoint inventory and coverage mapping.
- #33 — Read-only API contract validation.
- #34 — Quality gates and release preparation.

No production deployments or hardware configuration
changes were performed during release validation.

## v0.6.0 — Engineering & Type Safety Release

**Build, validate and integrate with confidence.**

Version 0.6.0 expands the typed SDK API and strengthens
engineering quality across the SDK and conformance toolkit.

### Public SDK additions

- Add PironmanMeasurements for typed telemetry snapshots.
- Add async_get_measurements() to PironmanClient.
- Provide typed numeric, boolean and text accessors.
- Distinguish missing fields from explicitly unavailable values.
- Preserve unknown vendor fields and nested raw measurements.
- Return independent copies of raw measurement payloads.

### Engineering quality

- Resolve all 61 initial conformance toolkit mypy findings.
- Introduce typed conformance and compatibility reports.
- Enforce strict typing across SDK and toolkit sources.
- Enforce 100% SDK statement and branch coverage.
- Validate installed-wheel consumer type contracts.
- Preserve Python 3.12, 3.13 and 3.14 CI validation.
- Extend release-specific quality gates.

### Validation evidence

| Quality validation | Result |
| --- | --- |
| SDK statement coverage | 100% |
| SDK branch coverage | 100% |
| Strict mypy | Zero errors |
| Conformance regression tests | 134 passed |
| Conformance reporting and CLI coverage | 97.16% |
| Physical conformance tests | 26/26 passed |
| Physical devices tested | Two Pironman 5 Max |
| Device software | 1.3.21 |
| Live typed measurement validation | Passed |
| Installed wheel typing | Passed |

Coverage figures apply to their respective measured source
modules and do not imply absence of all software defects.

### Usage

    measurements = await client.async_get_measurements()

    temperature = measurements.numeric("cpu_temperature")
    enabled = measurements.boolean("fan_running")
    available = measurements.contains("cpu_temperature")
    raw = measurements.raw()

### Compatibility

- Existing public SDK signatures and exports preserved.
- Existing raw API methods remain available.
- No new mandatory runtime dependencies.
- Python 3.12 or newer remains required.
- Existing asynchronous session ownership preserved.
- No changes to supported hardware write operations.
- No new physical hardware model compatibility is claimed.

Home Assistant Core and HACS dependency upgrades
remain separate changes.

### Hardware validation

Read-only validation completed on two physical Pironman
5 Max devices running software version 1.3.21.

Both devices passed strict conformance and repeated
typed measurement reads using a shared HTTP session.

No hardware writes or production deployments were performed.

### Development

- SDK engineering quality and typed measurement API: #29

This independently maintained project is not an official
SunFounder or Home Assistant product.


## v0.5.0 — Shared Measurement Contract

### Public SDK additions

- Add the optional numeric_measurement helper (#27).
- Preserve finite floats and arbitrary-size integers.
- Reject boolean and malformed numeric readings.
- Keep raw API responses unchanged.

### Reliability

- Reject invalid TCP port types (#26).
- Reject boolean and non-finite request timeouts (#26).
- Verify SDK import isolation from synchronous tooling.

### Quality assurance

- Expand numeric edge-case regression coverage.
- Preserve the complete SDK statement coverage gate.
- Preserve strict mypy and formatting checks.
- Extend installed-wheel public API validation.
- Validate the distribution independently of the source tree.

### Compatibility

- Existing valid client configurations remain supported.
- Existing API methods and hardware controls are preserved.
- No new mandatory runtime dependencies.
- Python 3.12 or newer remains required.
- Home Assistant Core and HACS dependency upgrades
  remain separate changes.

No new physical hardware compatibility is claimed.

### Pull requests

- #26 — SDK configuration and import isolation.
- #27 — Shared numeric measurement contract.


## v0.4.1 — Quality & Package Assurance

This maintenance release expands automated SDK quality
assurance without introducing new hardware features.

### Quality improvements

- Automated branch coverage reports.
- Installed-wheel validation across Python 3.12–3.14.
- Runtime dependency vulnerability auditing.
- Public API contract smoke tests.
- Automated Markdown validation.
- Machine-readable package and engineering evidence.

### Compatibility

- Existing public API preserved.
- No new mandatory runtime dependencies.
- Python 3.12 or newer remains required.
- Existing hardware support scope remains unchanged.

### Validation

- Existing SDK statement coverage gate remains at 100%.
- Existing conformance coverage gate remains enforced.
- Release distribution and installed-wheel validation.
- Dependency security and documentation checks.

No new physical-device validation is claimed.

### Pull requests

- #22 — Branch coverage and wheel validation.
- #23 — Package security and public API contract.
- #24 — Documentation and package evidence.

## v0.4.0 — API Conformance & Developer Toolkit


**Build, validate and compare Pironman API integrations.**

Version 0.4.0 introduces an independently maintained,
installable quality assurance toolkit for the Pironman
REST API.

### What's new

- Read-only live API conformance suite (#14).
- Automated conformance tool regression testing (#15).
- Vendor compatibility matrix and regression detection (#16).
- Installable CLI and optional dependencies (#17).
- Subprocess coverage and release quality gates (#18).

### Quality assurance

| Quality validation | Result |
| --- | --- |
| SDK regression tests | 200/200 |
| Conformance tool tests | 134/134 |
| Total automated tests | 334 |
| SDK statement coverage | 100.00% |
| Reporting, comparison and CLI coverage | 97.07% |
| Failed tests | 0 |
| Skipped tests | 0 |
| Previous physical CLI validation | 26/26 |

### Installation

```bash
python -m pip install "python-pironman[conformance]==0.4.0"
```

### Hardware validation

```bash
pironman-conformance \
    --host 192.0.2.10 \
    --model max \
    --strict \
    --output device-report.json
```

Use an authorized device address.

### Compatibility

- Existing SDK public API preserved.
- Python 3.12 or newer.
- No new mandatory runtime dependencies.
- Optional conformance dependencies.
- No hardware configuration changes by live tests.

### Resources

- [PyPI package](https://pypi.org/project/python-pironman/0.4.0/)
- [Conformance documentation](https://github.com/ChristophKomenda/python-pironman/tree/main/conformance)
- [Compatibility guide](https://github.com/ChristophKomenda/python-pironman/blob/main/conformance/COMPATIBILITY.md)
- [Home Assistant integration](https://github.com/ChristophKomenda/pironman5-homeassistant-container)
- [Support development](https://github.com/sponsors/ChristophKomenda)

This independently maintained MIT-licensed toolkit
is not an official SunFounder or Home Assistant product.


## v0.3.1 — Quality & Reliability

Released 2026-12-01.

### Quality assurance

- Expand API contract and backward compatibility tests (#10).
- Add async lifecycle and failure recovery tests (#11).
- Harden identity and capability contracts (#12).
- Validate concurrent multi-device communication.
- Verify cancellation and timeout recovery.
- Verify write safety and redirect rejection.
- Verify identity changes and capability isolation.
- Complete 200 automated tests with 100% statement coverage.

### Documentation

- Improve developer onboarding and SDK positioning.
- Document architecture and practical use cases.
- Expand hardware compatibility and validation guidance.
- Publish updated quality and reliability evidence.

### Compatibility

- No runtime behavior changes.
- No new runtime dependencies.
- Existing public API preserved.
- Python 3.12 or newer remains required.


# Device identity update

## v0.3.0

- Add API-based Ethernet identity resolution.
- Validate and normalize MAC addresses.
- Add async_get_device_identity().
- Never fall back automatically to virtual or WLAN interfaces.
- Document configured MAC stability limitations.


## 0.2.0

- Add eleven supported POST endpoints.
- Add typed fan, RGB and OLED controls.
- Validate control arguments before sending requests.
- Preserve existing read-only API methods.
- Add HTTP integration and error handling tests.
- Do not automatically retry hardware write operations.
- Exclude destructive system operations from the write API.


## Unreleased

- Modernize GitHub Actions to Node.js 24.
- Update README for the published PyPI package.
- Document installation, hardware validation and public API.


## 0.1.0

- Initialize standalone Python package.
- Add CI, packaging and development tooling.
- Document API architecture and source provenance.

- Add asynchronous read-only REST API client.
- Add structured API and connection exceptions.
- Support externally managed aiohttp sessions.
- Support IPv4, IPv6 and custom API ports.
- Add endpoint and failure-handling tests.
- Add read-only hardware validation example.

- Add typed device identity and capability metadata.
- Extract existing Pironman model detection.
- Accept optional upstream device UID.
- Distinguish unknown from unsupported capabilities.
- Add model and identity validation tests.

- Prepare initial public release.
- Add GitHub Trusted Publishing workflow.
- Validate installed wheel and package metadata.
- Require complete statement coverage in CI.
- Add release documentation and security policy.
