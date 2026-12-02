# SDK quality assurance

The SDK provides an asynchronous Python API
for supported Pironman devices.

## Automated validation

- Python compatibility matrix.
- Ruff linting and formatting.
- Strict type checking.
- Statement coverage requirements.
- Conformance tool regression tests.
- Package build and distribution validation.

## Evidence

CI-generated reports document test and package quality.
Hardware conformance requires separate device validation.

Coverage does not establish support for untested hardware.

## Compatibility

Public API changes require explicit review.
Backward compatibility must be assessed before releases.

## Security

Dependency auditing complements source analysis.
A successful audit does not guarantee absence
of all vulnerabilities.
