# Security evidence

## Purpose

Security evidence makes implemented controls
reviewable and reproducible.

Evidence must be associated with the relevant
source commit, package version and workflow run.

## Evidence inventory

| Evidence | Source |
| --- | --- |
| Dependency audit | Package security workflow |
| Runtime dependencies | Package security workflow |
| SDK coverage | Tests workflow |
| API contract coverage | Tests workflow |
| Runtime SBOM | Release workflow |
| SHA-256 checksums | Release workflow |
| Build metadata | Release workflow |
| Publishing attestations | Published PyPI files |

## Local security regression tests

Install the development dependencies in a virtual
environment located outside the repository:

```bash
python -m pip install -e ".[test,conformance]"
```

Run the security regression suite:

```bash
python -m pytest \
  tests/test_security_regression.py \
  tool_tests/test_security_contracts.py \
  --hypothesis-show-statistics
```

These tests do not require physical hardware.

## Verify distribution checksums

Download distributions and release evidence from
the same successful workflow run.

From the directory containing the distributions:

```bash
sha256sum -c ../evidence/SHA256SUMS
```

A successful result confirms consistency with the
recorded checksum manifest.

It does not establish independent build authenticity.

## Verify the SBOM

Inspect the generated CycloneDX JSON document.

Confirm that:

- The format and specification version are expected.
- Runtime components are present.
- The recorded environment matches the validation scope.
- The evidence belongs to the intended source commit.

## Release review

Before publishing:

- Review the intended release commit.
- Verify required CI checks.
- Review dependency audit findings.
- Inspect built distributions.
- Verify release evidence and checksums.
- Confirm publishing environment configuration.

After publishing:

- Verify published package versions.
- Verify distribution provenance and attestations.
- Compare published and validated distribution digests.

## Limitations

Security reports describe a particular validation run.

An audit with no findings does not prove that dependencies
are free of vulnerabilities.

An SBOM does not prevent dependency compromise.

Passing property-based tests do not establish exhaustive
input coverage.

See the [threat model](threat-model.md) for residual risks.
