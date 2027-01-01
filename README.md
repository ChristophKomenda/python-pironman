# python-pironman — Python SDK & API Conformance Toolkit

**Build. Validate. Ship with confidence.**

An independent, asynchronous Python SDK and API
conformance toolkit for SunFounder Pironman hardware.

**Get started with the Python SDK:** `python -m pip install python-pironman`

[PyPI package](https://pypi.org/project/python-pironman/) · [Quick start](#quick-start) · [API validation workflow](#validate-your-api)

Using Home Assistant instead? [Install the separate Pironman 5 integration](https://my.home-assistant.io/redirect/marketplace_repository/?owner=ChristophKomenda&repository=pironman5-homeassistant-container&category=integration) via HACS / Marketplace; Home Assistant manages the SDK dependency.

[![PyPI](https://img.shields.io/pypi/v/python-pironman?logo=pypi&logoColor=white)](https://pypi.org/project/python-pironman/)
[![Python](https://img.shields.io/pypi/pyversions/python-pironman)](https://pypi.org/project/python-pironman/)
[![Tests](https://github.com/ChristophKomenda/python-pironman/actions/workflows/tests.yml/badge.svg)](https://github.com/ChristophKomenda/python-pironman/actions/workflows/tests.yml)
[![Package security & API contract](https://github.com/ChristophKomenda/python-pironman/actions/workflows/package-security.yml/badge.svg?branch=main)](https://github.com/ChristophKomenda/python-pironman/actions/workflows/package-security.yml)
[![CodeQL](https://github.com/ChristophKomenda/python-pironman/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/ChristophKomenda/python-pironman/actions/workflows/codeql.yml)
[![License](https://img.shields.io/github/license/ChristophKomenda/python-pironman)](LICENSE)
[![GitHub Release](https://img.shields.io/github/v/release/ChristophKomenda/python-pironman)](https://github.com/ChristophKomenda/python-pironman/releases)

- **Build:** turn local hardware data into useful Python applications.
- **Validate:** verify API behavior and detect compatibility regressions.
- **Ship with confidence:** make integration decisions based on
  reproducible tests and real hardware evidence.

**One Python package. Two complementary workflows.**

| Build an application | Validate a hardware API |
| --- | --- |
| Read typed hardware measurements. | Run reproducible conformance checks. |
| Monitor and control supported devices. | Compare vendor software releases. |
| [Read your first device data](#quick-start) | [Create your first validation report](#validate-your-api) |

The conformance toolkit is optional.
Applications using only the SDK do not need
the additional testing dependencies.

[![SDK Statement Coverage](https://img.shields.io/badge/v0.7.0%20SDK%20statements-100%25-brightgreen)](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.7.0)
[![SDK Branch Coverage](https://img.shields.io/badge/v0.7.0%20SDK%20branches-100%25-brightgreen)](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.7.0)
[![Inventory and Contract Coverage](https://img.shields.io/badge/v0.7.0%20inventory%20%26%20contracts-100%25-brightgreen)](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.7.0)
[![Hardware Conformance](https://img.shields.io/badge/v0.7.0%20hardware%20checks-26%2F26-brightgreen)](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.7.0)

**Local-first · Async Python · Typed measurements ·
API contract testing · Endpoint coverage · Regression detection · MIT licensed**

[Quick start](#quick-start) ·
[Validate your API](#validate-your-api) ·
[Hardware compatibility](#hardware-compatibility) ·
[Quality evidence](#quality-and-hardware-validation) ·
[Documentation](#documentation)

## What's new in v1.1.0

The package is stable for the established SDK interface and conformance workflow.
Optional Ultra/PiPower 5 telemetry, API metadata and the nine extended hardware
controls are **experimental**: tested with offline contracts, not physically
validated. Explicit device capabilities and firmware support are required; no
automatic writes or new hardware compatibility are claimed. Experimental writes
remain outside the existing write-planning, authorization and recovery boundary.
See the [endpoint inventory](conformance/ENDPOINTS.md) and
[extended controls](docs/write-api.md#extended-hardware-controls-development-preview).

## What's new in v1.0.0

**A stable SDK. A reproducible validation workflow.
A clear path toward safer hardware conformance.**

| Capability | Status |
| --- | --- |
| Python SDK public API | Stable |
| Read-only API conformance | Available |
| Hardware capability profiles | Available |
| Write planning and dry-run reports | Available |
| Offline write planning comparison | Available |
| Transactional write conformance | Experimental |
| Automated live write testing | Not enabled |

The original stable v1.0.0 SDK implemented 15 REST endpoints: four read
operations and eleven explicitly invoked write operations.
Version 1.1.0 adds an experimental optional read-only API metadata endpoint;
see the [Ultra preview](docs/ultra-read-only-preview.md) for validation status.
It also includes nine explicit [extended hardware controls](docs/write-api.md#extended-hardware-controls-development-preview)
for temperature units, RGB LED count, RGB matrix and legacy OLED disk selection.
These are offline-tested previews, excluded from write planning and without
physical validation.

The new write planning toolkit verifies configuration
contracts and hardware capabilities without modifying
device settings.

Development validation completed on two physical
Pironman 5 Max devices running vendor software 1.3.21:

- Four successful dry-run profiles.
- Forty-four endpoint planning entries.
- Twenty-two unique device and endpoint combinations.
- Zero failed planning checks.
- Zero physical writes during dry-run.

### Choose your validation workflow

| Command | Purpose |
| --- | --- |
| `pironman-conformance` | Live read-only API testing |
| `pironman-report` | Structured test reporting |
| `pironman-compatibility` | Read API regression detection |
| `pironman-write-conformance` | Read-only write planning |
| `pironman-write-compatibility` | Offline planning comparison |

The transactional execution and recovery modules remain
experimental and are not part of the stable public API.

The write planning command does not perform hardware
writes. Planning success is not proof of write execution
or restoration compatibility.

[Write conformance guide](docs/write-conformance.md) ·
[Write compatibility guide](docs/write-compatibility.md) ·
[Physical validation](docs/hardware-validation.md) ·
[Release scope](docs/v1.0.0-release-readiness.md)

## Get started

**Choose the outcome you want to achieve.**

Python 3.12 or newer is required.
Use an activated virtual environment.

### Build a Python application

```bash
python -m pip install python-pironman
```

[Make your first read-only API connection](#quick-start).

### Validate a hardware API

```bash
python -m pip install "python-pironman[conformance]"
```

[Create your first conformance report](#validate-your-api).

### Monitor hardware in Home Assistant

Already using Home Assistant?

Install the [Pironman integration](https://github.com/ChristophKomenda/pironman5-homeassistant-container)
through HACS instead. Home Assistant manages its SDK dependency.

### Before you connect

- Python 3.12 or newer is available.
- SunFounder Pironman software is running.
- The local REST API is reachable from your application.
- The default API port is 34001.

The established SDK is stable; the extended hardware features remain experimental.
Pin versions for reproducible deployments.

No cloud account or MQTT broker is required.

## What's new in v0.7.0

**Know what is tested. Detect contract violations.
Release with confidence.**

The API Contract & Endpoint Coverage release extends
the independent Pironman REST API Conformance Toolkit
with explicit, reproducible validation of implemented
SDK endpoints and selected payload contracts.

| Your goal | What v0.7.0 provides |
| --- | --- |
| Understand API test scope | Inventory of 15 implemented SDK endpoints |
| Identify malformed API data | Explicit metadata and numeric payload checks |
| Keep test documentation accurate | Automated inventory-to-source verification |
| Prevent quality regressions | Independent inventory and contract coverage gates |
| Review validation evidence | Machine-readable CI reports and endpoint mappings |

**Validated release results:**

- 100% SDK statement coverage.
- 100% SDK branch coverage.
- 100% combined inventory and contract coverage.
- 31 additional automated tests passed.
- 26/26 published-package physical conformance checks.
- Two physical Pironman 5 Max devices.

[Explore the v0.7.0 release](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.7.0) ·
[Inspect the endpoint inventory](conformance/ENDPOINTS.md) ·
[Run your own validation](#validate-your-api)

> [!IMPORTANT]
> Endpoint inventory coverage describes implemented SDK
> routes, not every route exposed by the vendor.
> Live conformance remains read-only. Physical validation
> of additional hardware models is still required.

### Foundation introduced in v0.6.0

**Turn raw hardware data into reliable application decisions.**

- Typed telemetry snapshots through PironmanMeasurements.
- Typed numeric, boolean and text accessors.
- Explicit distinction between missing and unavailable values.
- Preservation of unknown vendor fields and raw measurements.
- Strict typing across SDK and conformance toolkit.
- Automated SDK statement and branch coverage gates.
- Installed-wheel consumer typing validation.

Existing raw API methods remain available.
No new mandatory runtime dependencies were introduced.

[Explore the v0.6.0 release](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.6.0) ·
[Measurement contract](docs/measurement-contract.md)

## Quick start

### 1. Install

Requires Python 3.12 or newer.

Install the package in a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install python-pironman
```

For reproducible deployments, pin a specific version:

```bash
python -m pip install python-pironman==1.0.0
```

### 2. Connect

Make sure your Raspberry Pi is running the SunFounder
Pironman software and its REST API is reachable.

The default API port is `34001`.

### 3. Read your first device data

```python
import asyncio

import aiohttp

from pironman import PironmanClient


async def main():
    async with aiohttp.ClientSession() as session:
        client = PironmanClient("192.0.2.10", session)

        info = await client.async_get_device_metadata()
        measurements = await client.async_get_measurements()

        print(info.name)
        print(info.model)
        print(info.version)
        print(measurements.numeric("cpu_temperature"))
        print(measurements.raw())


asyncio.run(main())
```

Replace `192.0.2.10` with the actual address
of your Pironman device.

This example is read-only and does not change
hardware settings.

The caller owns the aiohttp ClientSession.
The SDK never closes an externally managed session.

### First milestone: connected

You are ready when:

- The client returns your device metadata.
- Device measurements are available.
- The reported model matches your expected hardware,
  or its model information is explicitly unknown.

If these checks pass, you have completed
your first read-only API connection.

If a measurement is unavailable, inspect the raw
snapshot and device capabilities before treating
the missing value as a connection failure.

No Home Assistant installation, cloud account or MQTT
broker is needed to use the standalone SDK.

Next steps:

- [Handle connection failures safely](docs/developer-quickstart.md)
- [Understand device identity and capabilities](docs/device-identity.md)
- [Explore explicit hardware controls](docs/write-api.md)

## Validate your API

**Know whether your Pironman REST API is compatible
before releasing new software.**

The optional conformance toolkit is designed for
hardware vendors, QA engineers, integration maintainers
and hardware testers.

### 1. Install the toolkit

Requires Python 3.12 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install "python-pironman[conformance]==1.0.0"
```

No repository checkout is required.

### 2. Run a read-only hardware check

```bash
pironman-conformance \
    --host 192.0.2.10 \
    --model max \
    --strict \
    --output device-report.json
```

Replace the example address with your authorized
Pironman device. Adjust the expected model to match
your hardware.

The default REST API port is `34001`.

The command runs 13 live API tests covering device
metadata, measurements, configuration, capabilities,
Ethernet identity and repeated and concurrent reads.

Selected metadata and numeric payloads are also checked
against explicit SDK-level API contracts. Unknown fields
remain accepted for forward compatibility.

[Understand the validation scope](conformance/ENDPOINTS.md).

> [!NOTE]
> The toolkit performs read-only requests.
> It does not change fan, RGB, OLED or network settings.

### 3. First milestone: a validation report

The command prints a reduced JSON report and saves
it to the requested output file.

A fully passing strict-profile report contains:

```json
{
  "outcome": "passed",
  "summary": {
    "tests": 13,
    "failures": 0,
    "errors": 0,
    "skipped": 0,
    "passed": 13
  }
}
```

Illustrative excerpt from a successful report.

### Understand the result

| Exit status | Meaning | Next action |
| --- | --- | --- |
| `0` | Validation completed successfully | Retain the report and inspect test counts and skips |
| `1` | Conformance tests failed | Investigate the reported failures |
| `2` | API validation was not tested | Review the report and check prerequisites |
| `3` | Validation could not complete | Check the error, dependencies and output path |

Invalid command-line arguments can also produce exit status `2`.
In that case, review the usage message; a report may not exist.

A successful process exit does not necessarily mean every
optional capability was tested. Review the report summary.

Use `--help` to explore available parameters.
Choose a new report filename for every run;
existing reports are never overwritten by the live CLI.

### 4. Build a repeatable validation workflow

Establish a baseline before changing vendor software.

Store the report as a compatibility record.
Repeat the same validation after a vendor software
update and compare the results.

| Command | Purpose |
| --- | --- |
| `pironman-conformance` | Run live read-only API tests |
| `pironman-report` | Convert JUnit XML to reduced JSON |
| `pironman-compatibility record` | Attach compatibility metadata |
| `pironman-compatibility compare` | Detect API regressions |
| `pironman-compatibility matrix` | Generate a Markdown matrix |

[Conformance guide](conformance/README.md) ·
[Step-by-step vendor compatibility workflow](conformance/COMPATIBILITY.md)

This is an independently maintained SDK-level testing
tool, not an official SunFounder certification.

## Turn hardware data into useful applications

| Use case | What the SDK provides |
| --- | --- |
| Home Assistant integrations | Reusable asynchronous API client |
| Raspberry Pi monitoring | Access to hardware and system measurements |
| Infrastructure monitoring | Local and remote LAN device monitoring |
| IoT applications | Framework-independent hardware communication |
| Automation tools | Explicit fan, RGB and OLED controls |
| Hardware API testing | Structured access to supported REST endpoints |
| Device management | Typed device metadata and identity candidates |

The SDK provides communication primitives.
Dashboards, discovery workflows, alerting and application
logic are implemented by the consuming application.

## Capabilities at a glance

| Feature | Benefit |
| --- | --- |
| Async HTTP | Non-blocking communication using aiohttp |
| Local REST API | No external account or cloud dependency |
| Typed measurements | Access numeric, boolean and text telemetry safely |
| Typed metadata | Structured device and capability information |
| Model detection | Recognition of Pironman 5 family models |
| Device identity | Optional vendor UID and Ethernet identity candidate |
| Capability checks | Distinguish supported, unsupported and unknown peripherals |
| Structured exceptions | Handle API, connection and timeout failures |
| IPv4 and IPv6 | Flexible local network deployments |
| External HTTP sessions | Integrate with existing application lifecycles |
| Explicit hardware controls | Manage supported fan, RGB and OLED settings |
| Framework independence | No Home Assistant dependency |

## Architecture

The SDK separates hardware API communication
from application-specific behavior.

```text
Application / Home Assistant / Monitoring Tool
                     |
                     v
              python-pironman
                     |
              Local REST API
                     |
                     v
          SunFounder Pironman Software
                     |
                     v
              Pironman Hardware
```

Applications remain responsible for their own
state management, polling schedules, retry policies,
device registry and user-facing behavior.

This separation allows multiple applications to
reuse the same API client without duplicating
hardware communication logic.

## Hardware compatibility

Recognized Pironman family models:

| Model | Recognition | Physical validation |
| --- | --- | --- |
| Pironman 5 | Supported | Pending |
| Pironman 5 Mini | Supported | Pending |
| Pironman 5 Max | Supported | Passed |
| Pironman 5 Pro Max | Supported | Pending |

> [!IMPORTANT]
> Model recognition does not establish full hardware
> compatibility. Available data and controls depend on
> the hardware and installed vendor software.

Independent hardware validation and reproducible
test reports are welcome.

See [Hardware validation](docs/hardware-validation.md).

## API contract validation

The v0.7.0 toolkit introduces an explicit SDK endpoint
inventory and additional read-only payload validation.

- Four implemented read endpoints.
- Eleven implemented write endpoints.
- Automated inventory-to-SDK consistency checks.
- Explicit mapping to existing live conformance tests.
- Numeric and metadata contract validation.
- Independent coverage gates for inventory and contracts.

See the [SDK endpoint inventory](conformance/ENDPOINTS.md).

The inventory describes implemented SDK endpoints.
It does not establish complete vendor API coverage.
Live conformance remains read-only.

## Supported REST endpoints

### Read API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/v1.0/get-device-info` | Device metadata |
| GET | `/api/v1.0/get-data` | Hardware measurements |
| GET | `/api/v1.0/get-config` | Device configuration |
| GET | `/api/v1.0/get-ips` | Network metadata |

The network endpoint may not be available on older
vendor software versions.

GET methods do not modify hardware settings.

### Write API

Version 0.2.0 introduced explicit asynchronous
hardware control methods.

Supported control categories include:

- GPIO fan mode and LED mode.
- RGB power, color, brightness, style and speed.
- OLED power, rotation, pages and sleep timeout.

Example calls:

```python
await client.async_set_rgb_brightness(50)
await client.async_set_oled_enabled(True)
await client.async_set_fan_mode(3)
```

> [!WARNING]
> These examples change hardware settings.
> Always verify device capabilities before performing writes.

Typed write methods validate their arguments.
Applications remain responsible for determining
whether a particular device supports each operation.

Writes are never performed automatically during
setup or discovery.

A write timeout does not guarantee that the operation
was unsuccessful. Automatic write retries are not performed.

See the complete [Write API documentation](docs/write-api.md).

## Device identity and capabilities

### Device metadata

Typed device metadata is available through:

```python
info = await client.async_get_device_metadata()
```

The SDK separates model recognition from
physical device identity.

### Capability-aware applications

Capability checks distinguish three states:

| State | Meaning |
| --- | --- |
| `True` | Explicitly supported |
| `False` | Absent from valid peripheral metadata |
| `None` | Capability information unavailable or malformed |

Unknown capabilities must not automatically
enable hardware controls.

Examples of vendor capability names include
`oled`, `ws2812` and `storage`.

### API-based device identity

The client can retrieve an Ethernet MAC identity
candidate using the existing Pironman REST API:

```python
identity = await client.async_get_device_identity()
```

The implementation uses `mac_eth0` from `get-ips`.

Invalid, multicast and locally administered MAC
addresses are rejected. Missing identity information
returns `None`.

This is a configured Ethernet MAC, not a guaranteed
permanent or cryptographically authenticated
hardware identifier.

Consumers should persist their selected identity
and handle identity changes explicitly.

No ARP lookup, SSH connection or vendor software
modification is required.

The optional vendor-provided `device_uid` is accepted
when available. Its uniqueness and persistence are
not independently verified by the SDK.

Model identifiers are never used as physical device IDs.
No synthetic persistent hardware identifiers are generated.

See [Device identity and capabilities](docs/device-identity.md).

## Quality and hardware validation

**Confidence comes from evidence, not coverage alone.**

The project combines automated regression testing,
strict type checking, installed-package validation
and physical hardware conformance checks.

### Current release evidence — v0.7.0

| Validation | Result |
| --- | ---: |
| SDK statement coverage | 100% |
| SDK branch coverage | 100% |
| Inventory and contract combined coverage | 100% |
| New inventory and contract tests | 31 passed |
| Inventory-to-SDK consistency | Passed |
| Implemented SDK endpoints | 15 |
| Read endpoints | 4 |
| Write endpoints documented | 11 |
| Strict mypy | Passed |
| Installed-wheel validation | Passed |
| Published-package physical conformance | 26/26 |
| Physical devices tested | Two Pironman 5 Max |

These results are release-specific measurements.

Coverage describes execution of the measured source
modules, not the absence of all software defects.

All four implemented read endpoints have mapped live
conformance tests. Write endpoints are inventoried
but are not exercised by the read-only suite.

Other recognized hardware models still require
physical validation.

[Release evidence](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.7.0) ·
[Endpoint inventory](conformance/ENDPOINTS.md) ·
[Continuous integration](https://github.com/ChristophKomenda/python-pironman/actions)

<details>
<summary>View historical v0.6.0 quality evidence</summary>

### Version 0.6.0 validation

| Validation | Result |
| --- | ---: |
| SDK statement coverage | 100% |
| SDK branch coverage | 100% |
| Strict mypy | Zero errors |
| Conformance regression tests | 134 passed |
| Conformance reporting and CLI coverage | 97.16% |
| Physical conformance checks | 26/26 passed |
| Physical devices tested | Two Pironman 5 Max |
| Device software | 1.3.21 |
| Live typed measurement validation | Passed |
| Installed-wheel typing | Passed |

These are measured, release-specific results.

Coverage applies to the respective source modules.
It does not guarantee absence of defects or universal
hardware compatibility.

Physical validation covers two Pironman 5 Max devices.
Other recognized models still require real-device testing.

[Release evidence](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.6.0) ·
[Continuous integration](https://github.com/ChristophKomenda/python-pironman/actions) ·
[Hardware validation](docs/hardware-validation.md)

</details>

### Validate your own environment

1. Run the read-only conformance toolkit.
2. Review the report, including skipped checks.
3. Save a versioned compatibility baseline.
4. Repeat after changing vendor software.
5. Compare the results before deploying.

[Start your validation](#validate-your-api).

### Historical validation evidence

### Physical device validation

<details>
<summary>View historical v0.1.0 hardware test results</summary>

Version 0.1.0 was validated on two separate physical
Pironman 5 Max devices running API version 1.3.21.

| Validation | Device A | Device B |
| --- | --- | --- |
| Connection | Local | Remote LAN |
| Measurement fields | 36 | 47 |
| Read-only REST API | Passed | Passed |
| Model detection | Passed | Passed |
| OLED capability | Supported | Supported |
| WS2812 capability | Supported | Supported |
| Storage capability | Supported | Supported |

The published PyPI package was installed in a clean
Python environment and tested against both devices.

</details>

### Version 0.2.0 validation

<details>
<summary>View historical hardware control validation</summary>

| Validation | Result |
| --- | --- |
| Implemented REST endpoints exercised | 15 |
| Physical Pironman 5 Max devices | 2 |
| Automated tests | 126 passed |
| Statement coverage | 100% |
| Changed settings successfully restored | 20 |
| Fan mode validation | Same-value writes |

These results describe the documented release-specific
validation, not a guarantee of current or universal coverage.

See [Hardware validation](docs/hardware-validation.md)
and [GitHub Actions](https://github.com/ChristophKomenda/python-pironman/actions)
for available validation evidence.

</details>

### Version 0.4.0 — API Conformance & Developer Toolkit

<details>
<summary>View historical v0.4.0 release evidence</summary>

The standalone SDK now includes an independently
maintained API compatibility and regression testing toolkit.

| Quality validation | Result |
| --- | --- |
| SDK regression tests | 200/200 |
| Conformance tool tests | 134/134 |
| Total automated tests | 334 |
| SDK statement coverage | 100.00% |
| Reporting, comparison and CLI coverage | 97.07% |
| Failed tests | 0 |
| Skipped tests | 0 |
| Published-package physical CLI validation | 26/26 |

The toolkit includes:

- Read-only live API conformance testing.
- Standard and strict compatibility profiles.
- Device identity and capability validation.
- Vendor software compatibility records.
- Automated regression and improvement detection.
- JSON reporting and Markdown compatibility matrices.
- Installable command-line tools.
- Python subprocess coverage.

The SDK retains its existing public API and runtime
dependencies. Conformance dependencies are optional.

Coverage figures refer to the measured modules.
They do not guarantee complete branch coverage,
universal compatibility or absence of defects.

</details>

### Version 0.3.1 — Quality & Reliability

<details>
<summary>View earlier reliability and API contract tests</summary>

This release strengthens the public SDK contracts
without changing runtime behavior or dependencies.

| Validation | Result |
| --- | --- |
| Automated tests | 200 passed |
| Statement coverage | 100% |
| Failed tests | 0 |
| Skipped tests | 0 |
| Runtime changes | None |
| New runtime dependencies | None |

Regression coverage includes:

- Legacy and future vendor API payload compatibility.
- Preservation of zero, false, null and missing values.
- Concurrent requests and multi-device isolation.
- Recovery after API failures, cancellation and timeouts.
- Externally managed HTTP session preservation.
- No automatic retries of ambiguous hardware writes.
- Rejection of unexpected write redirects.
- Ethernet identity changes, loss and recovery.
- Explicit versus unknown hardware capabilities.
- Immutable device metadata snapshots.

These contracts are exercised against simulated local
HTTP servers, without modifying physical hardware.

The additional tests incorporate lessons from production
Home Assistant deployments and preparation for a potential
Home Assistant Core integration.

Related pull requests:

- [API contract and backward compatibility](https://github.com/ChristophKomenda/python-pironman/pull/10)
- [Async reliability and recovery](https://github.com/ChristophKomenda/python-pironman/pull/11)
- [Identity and capability safety](https://github.com/ChristophKomenda/python-pironman/pull/12)

These results do not guarantee complete branch coverage,
universal hardware compatibility or absence of defects.

</details>

### Development quality

The project uses:

- Python 3.12, 3.13 and 3.14 CI testing.
- Strict mypy type checking across SDK and toolkit.
- Enforced SDK statement and branch coverage.
- Installed-wheel consumer type validation.
- Ruff linting and formatting.
- Automated asynchronous HTTP tests.
- Wheel and source distribution validation.
- Clean package installation testing.
- Automated PyPI Trusted Publishing.

Statement coverage does not guarantee complete
branch coverage or absence of defects.

### Development status

The SDK package is classified as stable for its established interface.
Experimental hardware extensions require further physical validation.

Physical validation is strongest for Pironman 5 Max.
Additional hardware models and long-term reliability
require further validation.

Consumers should pin dependency versions and review
release notes before upgrading.

## Documentation

| Resource | Purpose |
| --- | --- |
| [Developer quick start](docs/developer-quickstart.md) | First connection, error recovery and safe application design |
| [Live API conformance](conformance/README.md) | Validate physical devices |
| [Vendor compatibility](conformance/COMPATIBILITY.md) | Compare software releases and detect regressions |
| [Endpoint inventory](conformance/ENDPOINTS.md) | Inspect implemented SDK routes and live test mappings |
| [Architecture](docs/architecture.md) | Understand the SDK design |
| [Device identity](docs/device-identity.md) | Identity and capability handling |
| [Write API](docs/write-api.md) | Hardware control methods |
| [Hardware validation](docs/hardware-validation.md) | Physical test results |
| [Release process](docs/releasing.md) | Packaging and publication |
| [Contributing](CONTRIBUTING.md) | Development and contributions |
| [Security policy](SECURITY.md) | Responsible vulnerability reporting |
| [Release history](https://github.com/ChristophKomenda/python-pironman/releases) | Version-specific changes |

## Ecosystem

The SDK is designed as a reusable component
for the wider Pironman software ecosystem.

| Project | Role |
| --- | --- |
| [Pironman Home Assistant integration](https://github.com/ChristophKomenda/pironman5-homeassistant-container) | Native Home Assistant entities and automation |
| [python-pironman](https://pypi.org/project/python-pironman/) | Independent asynchronous Python SDK |
| [SunFounder Pironman software](https://github.com/sunfounder/pironman5) | Vendor hardware service |

Related upstream work:

- [Upstream device identity proposal](https://github.com/sunfounder/pironman5/pull/130)

This standalone library also provides the foundation
for a proposed Home Assistant Core integration.

[View the Core proposal](https://github.com/home-assistant/core/pull/196000).

The proposal remains subject to Home Assistant's
review and acceptance process. Core inclusion is
not guaranteed.

Vendor developers, integration maintainers and
hardware testers are welcome to contribute to
API compatibility, reliability and documentation.

## Frequently asked questions

### Do I need Home Assistant?

No. python-pironman is a standalone Python library
without a Home Assistant dependency.

### Can I monitor a remote Raspberry Pi?

Yes. The Pironman REST API must be reachable
from the machine running the Python application.

### Does the SDK replace the SunFounder software?

No. The SDK consumes the REST API provided by
the existing vendor hardware service.

### Does the SDK require MQTT?

No. It communicates directly with the local REST API.

### Can I control Pironman fans, RGB and OLED?

Yes, where supported by the hardware and vendor API.
Use explicit write methods and verify capabilities
before sending commands.

### Can hardware manufacturers reuse this SDK?

Yes. The MIT-licensed library is intended to be
reusable by independent developers, integrators
and hardware vendors, subject to its license.

### Do I need the conformance dependencies?

No. Install the base SDK for Python integration
development. The optional `[conformance]` extra
adds dependencies for running the live test suite.

### Can hardware vendors test their own software?

Yes. The toolkit can exercise a reachable Pironman
REST API and compare reports from vendor software
versions using matching test configurations.

### Does 100% SDK coverage guarantee compatibility?

No. Statement coverage measures which source
statements are executed during automated testing.

Physical hardware validation remains necessary.

### Is this an official SunFounder SDK?

No. This is an independently maintained
open-source project.

### Is the REST API safe to expose publicly?

The vendor API is intended for trusted local networks.
Do not expose it directly to the public internet.

See the [Security policy](SECURITY.md).

## Development

Clone the repository:

```bash
git clone https://github.com/ChristophKomenda/python-pironman.git
cd python-pironman
```

Create a development environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test,conformance]"
```

Check code quality:

```bash
ruff check .
ruff format --check .
mypy --no-incremental src conformance
```

Run the SDK statement and branch coverage gate:

```bash
python -m pytest tests \
    --cov=pironman \
    --cov-branch \
    --cov-report=term-missing \
    --cov-fail-under=100
```

Run the conformance tool regression tests:

```bash
python -m pytest tool_tests/ \
    --cov=conformance.report \
    --cov=conformance.compatibility \
    --cov=conformance.cli \
    --cov-report=term-missing \
    --cov-fail-under=95
```

Run the inventory and contract quality gate:

```bash
python -m pytest tool_tests/test_inventory.py \
    tool_tests/test_contracts.py \
    --cov=conformance.inventory \
    --cov=conformance.contracts \
    --cov-branch \
    --cov-report=term-missing \
    --cov-fail-under=95
```

These automated tests use simulated APIs and
do not require physical hardware.

Read hardware measurements:

```bash
python examples/read_device.py 192.0.2.10
```

Read typed hardware metadata:

```bash
python examples/read_metadata.py 192.0.2.10
```

Replace the example address with your actual device.

## Contributing

Help make Pironman compatibility easier to verify.

**Start with one device, one report or one improvement.**

**You do not need to contribute code to make a difference.**

A useful compatibility report includes:

- Your Pironman hardware model.
- The vendor software version.
- The Python SDK version.
- The conformance profile and expected model.
- A redacted report with reproducible results.

Successful hardware checks are valuable feedback, too.

A passing report can help establish compatibility
evidence for other users of the same hardware model.

A failing report can help identify an API regression
before it affects more integrations.

If you maintain vendor software, repeat the same
conformance configuration before and after updates
to identify potential API regressions.

[Run the hardware validation guide](docs/hardware-validation.md)
· [Compare vendor software releases](conformance/COMPATIBILITY.md)

Your results can help other developers understand which
hardware and API combinations have been verified.

- Report reproducible API issues.
- Share hardware compatibility results.
- Improve tests and documentation.
- Suggest new API capabilities.
- Contribute fixes and improvements.

[Open an issue](https://github.com/ChristophKomenda/python-pironman/issues) ·
[Contributing guidelines](CONTRIBUTING.md)

Please redact IP addresses, MAC addresses, credentials
and other sensitive information before sharing logs.

## License

Licensed under the [MIT License](LICENSE).

This project is independently maintained and is not
an official SunFounder or Home Assistant product.

## Maintainer

Developed and maintained by
[Christoph Komenda](https://github.com/ChristophKomenda).

Built for developers and the local-first
Raspberry Pi and Pironman community.

<!-- github-sponsors:begin -->

## Support open-source development

If python-pironman helps you build your application,
consider starring the repository, sharing hardware
feedback or supporting continued development.

[![Sponsor on GitHub](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/ChristophKomenda)

Sponsorship is voluntary and supports continued
testing, documentation and maintenance.

<!-- github-sponsors:end -->
