# CI dependency lockfiles

These dependency groups are intended for CI, testing,
security validation and release engineering.

They do not change the supported runtime dependency ranges
declared in the Python package metadata.

## Generation

Lockfiles are generated on the matching GitHub Actions
Python environments using pip-tools and SHA-256 hashes.

Generated lockfiles must be reviewed before being committed
or adopted by production release workflows.

## Installation

Install reviewed lockfiles using `pip install --require-hashes`.

Lockfiles are specific to their supported Python and CI
platform environment.

The lockfile generation environment is a separate bootstrap
trust boundary. Its dependencies require additional hardening.

## Runtime compatibility

The SDK retains flexible runtime dependency requirements
to support downstream applications, including Home Assistant.
