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

The lockfile generation environment uses independently reviewed,
hash-pinned bootstrap lockfiles.

## Runtime compatibility

The SDK retains flexible runtime dependency requirements
to support downstream applications, including Home Assistant.

## Reviewed CI lockfiles

The `locks/` directory contains reviewed dependency resolutions
for Linux CI runners and Python 3.12, 3.13 and 3.14.

CI and release workflows install dependencies with mandatory
SHA-256 hash verification.

Local project and wheel installations use `--no-deps` after
installing the corresponding dependency lockfile.

CI distribution builds use `--no-isolation` with the build
backend already installed from a reviewed lockfile.

The lockfile generator remains a separate bootstrap trust boundary.
Its environment is installed from reviewed bootstrap lockfiles.
Regenerated lockfiles must be reviewed before adoption.

These controls do not change downstream package requirements.

## Bootstrap and local wheel integrity

The `bootstrap/` directory contains Python-specific lockfiles for
pip-tools and its transitive dependencies.

The bootstrap environment is isolated from the runner environment.
All bootstrap packages are installed with mandatory SHA-256 hashes.

CI workflow SDK installations build wheels without build isolation
using previously hash-verified build dependencies.

Locally generated wheels are installed with `--no-index`,
`--no-deps` and `--require-hashes`.

The wheel hash verifies local artifact integrity. It does not
independently establish source authenticity or reproducible builds.

Downstream installation requirements remain unchanged.
