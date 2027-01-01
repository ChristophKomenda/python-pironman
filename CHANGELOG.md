# Changelog

## v1.1.0 — Stable SDK with experimental hardware extensions (2027-01-01)

- Publish the established SDK and read-only conformance toolkit as a stable package. Existing API signatures and runtime dependencies remain compatible.
- Include optional API metadata, Ultra/PiPower 5 telemetry and nine extended hardware controls as **experimental**, offline-tested features. No physical validation of these extensions or new hardware compatibility is claimed.
- Preserve the existing eleven-route write-planning, authorization and recovery boundary. No automatic hardware writes are introduced.
- Stable package status applies to the established interface, not to the experimental features. Hardware validation remains required before these features graduate from experimental status.

## v1.1.0-alpha.2 — Extended hardware control preview

- Add nine explicit REST controls for temperature units, RGB LED count, RGB matrix enable, effects, primary/secondary color, brightness and speed, plus legacy OLED disk selection.
- Register 25 SDK routes (5 GET, 20 POST). Preserve the established eleven-route write-planning, authorization and recovery boundary.
- Validate input, HTTP payloads and failure handling offline. Full SDK and toolkit CI on Python 3.12–3.14 passed for PR #75.
- No automatic writes or physical hardware validation; use only with confirmed model/firmware capabilities. OLED disk selection is deprecated by the vendor.
- Existing runtime dependencies and public methods remain compatible. Stable v1.0.1 remains the recommended production release.

## v1.1.0-alpha.1 — Ultra read-only development preview

This candidate prepares optional telemetry for the Pironman 5 Ultra
and PiPower 5. The published stable release remains v1.0.1.

### Added

- Recognize explicit Ultra and the vendor's legacy UPS variant identifiers.
- Read optional API version metadata through `async_get_api_info()`.
- Normalize reported PiPower 5 voltage, current, battery level and source.
- Derive input and output power only from paired valid measurements.
- Register the optional read-only route in the SDK conformance inventory.

### Validation and limitations

- Existing SDK signatures and runtime dependencies remain unchanged.
- The new read-only endpoint and telemetry use synthetic contract tests.
- No physical Ultra/PiPower 5 runtime validation or new write support is claimed.
- The new endpoint has no mapped physical live tests yet.
- Extended diagnostics from SunFounder pm_auto #31 remain separate.

The candidate must pass the existing CI and release-integrity gates
before any optional pre-release publication. Stable release and Home
Assistant dependency migration require physical validation and verified
published package provenance, respectively.

## v1.0.1 — Reliability & Compatibility

This maintenance release strengthens hardware model
recognition and hardware profile isolation.

### Fixed

- Reject contradictory explicit hardware model metadata.
- Reject unknown explicit model identifiers instead of
  falling back to a known display name.
- Prevent ambiguous metadata from resolving an existing
  hardware write profile.
- Preserve recognition of consistent legacy metadata.
- Preserve explicit manual model selection.

### Compatibility

- Existing public SDK signatures and exports preserved.
- Existing dataclass structures preserved.
- Existing CLI entry points preserved.
- Existing runtime dependencies preserved.
- Python 3.12 or newer remains required.
- Ambiguous or unknown model metadata may now resolve
  to an unknown model rather than a known model.

### Validation of the patch candidate

| Validation | Result |
| --- | ---: |
| Pre-patch baseline regression tests | 682/682 |
| Hardening PR GitHub checks | 14/14 |
| SDK branch coverage gate | 100% |
| Physical Max devices | 2 |
| Device and SDK combinations | 6/6 |
| Native HA 2026.11.1 test suites | 8/8 |
| HA 2026.12.0 import and configuration checks | Passed |
| Public API snapshot comparison | Passed |

Physical read-only validation compared SDK v0.8.0,
v1.0.0 and the patch candidate.

Home Assistant validation used isolated environments.
Full native runtime regression was performed on
Home Assistant 2026.11.1.

No new hardware support or physical write conformance
is claimed. No production deployment was performed.

### Development

- #61 — Hardware metadata hardening and profile isolation.


## v1.0.0 — Stable SDK & API Conformance Toolkit

**Build. Validate. Secure. Ship with confidence.**

The first stable major release establishes a public
Python SDK compatibility baseline and expands the
API conformance toolkit with read-only write planning
and offline compatibility reporting.

### Stable SDK

- Preserve the existing asynchronous Python SDK API.
- Typed device metadata and hardware measurements.
- Four implemented GET endpoints.
- Eleven implemented POST endpoints.
- Explicit hardware controls with argument validation.
- Existing runtime dependencies preserved.
- Python 3.12 or newer remains required.

### API conformance toolkit

- Installable read-only API validation.
- Hardware- and version-specific configuration profiles.
- Explicit write endpoint configuration contracts.
- Safe and extended write planning profiles.
- Structured, redacted JSON reports.
- Offline write planning compatibility comparisons.
- Endpoint-level planning regression detection.
- Five installable CLI commands.

### Experimental write conformance

- Explicit write authorization policy.
- Transactional write and restoration architecture.
- Persistent recovery evidence.
- Device-specific local process locking.
- Typed SDK write dispatch.
- Device-bound recovery orchestration.
- Conservative ambiguous-write handling.
- Configuration side-effect detection foundation.

Experimental execution and recovery modules are not
covered by the stable public API compatibility promise.

The public write planning command remains read-only.
No automated live write conformance CLI is enabled.

### Physical development evidence

Two physical Pironman 5 Max devices running vendor
software version 1.3.21 were inspected.

| Validation | Result |
| --- | ---: |
| Physical devices | 2 |
| Successful dry-run profiles | 4/4 |
| Endpoint planning entries | 44 |
| Unique device/endpoint combinations | 22 |
| Failed planning checks | 0 |
| Physical writes during dry-run | 0 |

Planning eligibility is not successful live write
conformance or verified physical restoration.

### Release engineering

- Strict type checking and formatting.
- SDK statement and branch coverage gates.
- Toolkit regression testing.
- Distribution security validation.
- Installed-wheel compatibility checks.
- Hash-verified CI dependencies.
- Runtime software bill of materials.
- SHA-256 distribution integrity checks.
- PyPI Trusted Publishing and attestations.

### Compatibility boundaries

- Stable SDK public interfaces are documented.
- Experimental toolkit internals may change.
- Additional hardware models require separate validation.
- Vendor request completion semantics remain unresolved.
- Version-bound recovery records remain future work.
- Complete runtime configuration guard integration
  remains future work.
- General-purpose automated hardware write testing
  is not enabled.

No new hardware certification is claimed.
No automatic production deployment is performed.

### Development

Consolidated release-readiness pull request: #60.

## v0.8.0 — Security & Supply Chain Hardening

**Build. Validate. Secure. Ship with confidence.**

This release strengthens the software supply chain,
security testing, distribution integrity and repository
governance of the Pironman SDK and conformance toolkit.

### Supply chain security

- Pin remote GitHub Actions to immutable commit hashes.
- Enforce least-privilege workflow permissions.
- Add Dependabot dependency monitoring.
- Integrate 18 hash-verified Python dependency lockfiles.
- Validate Python 3.12, 3.13 and 3.14 environments.
- Require SHA-256 verification for locked dependencies.
- Disable dynamic build dependency resolution in CI.

### Security testing

- Add Hypothesis-based property testing.
- Expand API security regression tests.
- Validate malformed responses and endpoint restrictions.
- Add CodeQL static security analysis.
- Integrate automated OpenSSF Scorecard assessments.
- Preserve SDK statement and branch coverage gates.

### Distribution and release integrity

- Define explicit source distribution boundaries.
- Validate wheel and source archive contents.
- Reject unsafe archive paths and unwanted local artifacts.
- Generate CycloneDX runtime software bills of materials.
- Generate and verify SHA-256 distribution checksums.
- Record machine-readable release build metadata.
- Configure PyPI Trusted Publishing and attestations.

### Repository security and governance

- Enable secret scanning and push protection.
- Enable Dependabot security updates.
- Protect the main branch with seven required CI checks.
- Restrict PyPI deployments to the main branch.
- Document the SDK threat model and security boundaries.
- Enable private vulnerability reporting.
- Document coordinated vulnerability disclosure.

### Security assessment baseline

| Assessment | Result |
| --- | ---: |
| Initial OpenSSF Scorecard | 5.6/10 |
| OpenSSF assessment after hardening | 6.4/10 |
| Security policy assessment | 10/10 |
| Workflow token permissions | 10/10 |
| Dangerous workflow assessment | 10/10 |
| Pinned dependencies assessment | 7/10 |
| Open CodeQL alerts at initial scan | 0 |
| Validated dependency lockfiles | 18 |
| Pinned dependency entries | 690 |
| SHA-256 hash entries | 20,172 |

The OpenSSF assessment dated December 4, 2026,
covers commit `0596cb2a8cb41018a53a37546fae6bddd1e9f615`.

Branch protection is active but could not be evaluated
by that Scorecard run due to token permissions.

These results are engineering evidence, not a security
certification or a guarantee of vulnerability-free software.

### Compatibility

- Existing SDK public API preserved.
- No new mandatory runtime dependencies.
- Existing runtime dependency ranges preserved.
- Python 3.12 or newer remains required.
- No new hardware compatibility claims.
- Home Assistant dependency updates remain separate.
- No automatic hardware writes or production deployments.

### Remaining security boundaries

- Lockfile generator bootstrap hardening remains planned.
- Independent documentation tooling remains a trust boundary.
- The local vendor REST API uses unencrypted HTTP.
- Hash verification does not establish dependency safety.
- Independent code review and recognized fuzzing
  infrastructure remain future improvements.

### Pull requests

- #36 — CI supply chain hardening.
- #42 — Release integrity and SBOM evidence.
- #43 — API security regression and property-based tests.
- #44 — Threat model and security evidence.
- #45 — CodeQL and OpenSSF Scorecard.
- #46 — Coordinated vulnerability disclosure.
- #47 — Distribution security boundaries.
- #48 — Hash-verified dependency lockfile generation.
- #49 — Hash-verified CI and release dependencies.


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
