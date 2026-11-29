# Release process

## Preconditions

- All CI checks successful.
- Complete statement coverage.
- Valid wheel and source distribution.
- Successful installation from the built wheel.
- Hardware validation documented.
- PyPI project name verified.
- Trusted Publisher configured.

## PyPI Trusted Publisher

Configure a pending publisher on PyPI:

- Project: python-pironman
- Owner: ChristophKomenda
- Repository: python-pironman
- Workflow: release.yml
- Environment: pypi

Create the corresponding GitHub Actions environment.

Restrict deployments to the main branch.

Require manual approval where supported.

## Release validation

Run the Release workflow with publish disabled.

Inspect the build, tests and distribution artifacts.

## Publication

Run the Release workflow with publish enabled only
after successful validation and publisher configuration.

Verify installation from production PyPI.

Create the corresponding GitHub tag and release.

Published versions must not be overwritten.

## Initial scope

Version 0.1.0 provides read-only communication,
typed device metadata and capability detection.

Persistent hardware identity depends on the
optional vendor-provided device_uid field.

Only Pironman 5 Max has been physically validated.

This is an independently maintained library.
It is not an official SunFounder or Home Assistant
product.
