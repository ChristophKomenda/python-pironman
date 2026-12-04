# Security policy

## Reporting vulnerabilities

Report suspected vulnerabilities through
[GitHub private vulnerability reporting](https://github.com/ChristophKomenda/python-pironman/security/advisories/new).

Please allow the maintainer to investigate and coordinate
remediation before publicly disclosing vulnerability details.

The project follows a coordinated vulnerability disclosure
approach. Reports are reviewed on a best-effort basis.

Security advisories will be published when appropriate.
No fixed response or remediation timeframe is guaranteed.


Please use GitHub private vulnerability reporting
when enabled for this repository.

If private reporting is unavailable, request a private
communication channel without disclosing exploit details.

Do not publish credentials, device identifiers or
unsanitized hardware diagnostics in public issues.

A useful report includes:

- Affected package version.
- Affected component or workflow.
- Expected and observed behavior.
- Minimal, sanitized reproduction.
- Potential security impact.

Do not test systems without authorization.

## Network security

The Pironman REST API is intended for trusted local networks.

Do not expose the API directly to the internet.

The library does not require cloud access or external accounts.

Local HTTP communication is not encrypted or authenticated
by the SDK.

Applications remain responsible for network access controls
and authorization of hardware operations.

## Supply chain security

The project uses:

- Immutable GitHub Action references.
- Restricted workflow permissions.
- Runtime dependency auditing.
- Automated dependency update configuration.
- PyPI Trusted Publishing.

No permanent PyPI API token is required.

## Release integrity

The release workflow generates:

- Runtime dependency inventory.
- CycloneDX software bill of materials.
- SHA-256 distribution checksums.
- Build metadata identifying the source commit.

Publishing attestations are enabled in the release workflow.

Published attestations must be verified separately.

## API security testing

The project includes security regression tests and
property-based API contract tests.

Tests use synthetic data and local HTTP test servers.

No additional mandatory SDK dependencies are required
for the security regression suite.

## Security boundaries

Test coverage is not proof of vulnerability absence.

The SDK does not guarantee vendor API security,
device authenticity or network confidentiality.

See the [threat model](docs/threat-model.md) for implemented
controls, security assumptions and residual risks.
