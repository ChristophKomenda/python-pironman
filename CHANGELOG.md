# Changelog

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
