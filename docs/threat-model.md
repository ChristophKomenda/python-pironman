# Threat model

## Purpose

This document describes the security boundaries,
implemented controls and residual risks of python-pironman.

It is not a security certification or penetration test.

## Scope

The threat model covers:

- The Python SDK.
- The optional API conformance toolkit.
- External Python dependencies.
- GitHub Actions workflows.
- Distribution build and publication.
- Communication with local Pironman REST APIs.

Vendor firmware, host operating systems and consuming
applications are outside the direct control of this project.

## Assets

Security-relevant assets include:

- Source code and release workflows.
- Published Python distributions.
- Package publication identities.
- Hardware configuration and control operations.
- Device identity and telemetry.
- Compatibility and conformance evidence.

## Trust boundaries

```text
Application / Home Assistant
             |
       Python SDK
             |
      Local HTTP API
             |
     Vendor software
             |
      Pironman device
```

The application is responsible for selecting trusted
devices and managing its HTTP session.

The SDK must treat API responses as untrusted input.

The local HTTP API does not provide an authenticated
or encrypted transport through this SDK.

## Supply chain security

| Threat | Control |
| --- | --- |
| Mutable Action references | Full commit SHA pinning |
| Known dependency vulnerabilities | Runtime dependency auditing |
| Persistent publishing credentials | PyPI Trusted Publishing |
| Unnecessary workflow privileges | Restricted permissions |
| Persisted checkout credentials | Disabled persistence |
| Untracked dependencies | CycloneDX runtime SBOM |
| Distribution corruption | SHA-256 checksums |
| Unknown build origin | Build and commit metadata |
| Dependency update regressions | Automated tests and review |

Publishing attestations are explicitly enabled.

Their availability and validity must be verified
against the published distributions after release.

## API security

| Threat | Control |
| --- | --- |
| Unexpected redirects | Redirects disabled |
| Unbounded request duration | HTTP request timeout |
| Invalid response status | HTTP and API status checks |
| Malformed JSON | Response error handling |
| Unsupported write endpoints | Endpoint allowlist |
| Invalid typed control values | Argument validation |
| Unexpected payload types | Contract validation |
| Numeric type confusion | Finite-number checks |
| Raw values in violations | Value-free contract errors |

Contract validation is provided by the toolkit.

It is not an automatic validation layer for every
SDK response or every vendor API endpoint.

Typed write methods validate their arguments.
The low-level write interface must be used carefully.

## Security regression testing

Security regression tests include:

- Property-based payload validation.
- Numeric and metadata type boundaries.
- Unknown-field compatibility.
- Contract violation information exposure.
- Unsupported write endpoints.
- Invalid RGB brightness arguments.
- GET and POST redirect protection.
- Strict API success status handling.
- Malformed JSON responses.

Generated inputs are bounded and reproducible.

Transport tests use local test servers.
No fuzzing is performed against physical devices.

Hypothesis is a development-only dependency.

## Release evidence

The release workflow generates:

- Python wheel and source distribution.
- Runtime dependency inventory.
- CycloneDX SBOM.
- SHA-256 distribution checksums.
- Build and source commit metadata.

Distribution checksums are verified before publication.

A successful checksum comparison establishes
consistency with the recorded checksums, not the
trustworthiness of the complete build environment.

The SBOM describes a resolved runtime environment.
It does not represent every possible dependency resolution.

## Residual risks

The following risks remain:

- Compromised maintainer accounts.
- Compromised build runners or build dependencies.
- Previously unknown dependency vulnerabilities.
- Malicious code in a reviewed and pinned Action.
- Unauthenticated or unencrypted local HTTP traffic.
- Compromised vendor software or hardware.
- Oversized or deeply nested API responses.
- Application-level authorization mistakes.
- Misuse of the low-level write interface.

The SDK is not a network security boundary.

Deployments should isolate hardware interfaces
from untrusted networks and restrict device access.

## Security assumptions

- The application selects trusted hardware endpoints.
- The local network is appropriately protected.
- Hardware control operations are explicitly requested.
- Consumers manage their own authorization policies.
- Maintainers review dependency and workflow changes.

## Non-goals

This project does not provide:

- Vendor firmware security certification.
- Network intrusion detection.
- Universal API authentication.
- Transport encryption for unsupported vendor APIs.
- Guarantees against all supply chain attacks.
- Security certification based on test coverage.

## Maintenance

Review this threat model when:

- New API endpoints are introduced.
- Runtime dependencies change.
- Publishing workflows change.
- Hardware control capabilities expand.
- Security vulnerabilities are reported.

See the [security policy](../SECURITY.md).
