# Python Pironman

[![PyPI](https://img.shields.io/pypi/v/python-pironman)](https://pypi.org/project/python-pironman/)
[![Python](https://img.shields.io/pypi/pyversions/python-pironman)](https://pypi.org/project/python-pironman/)
[![Tests](https://github.com/ChristophKomenda/python-pironman/actions/workflows/tests.yml/badge.svg)](https://github.com/ChristophKomenda/python-pironman/actions/workflows/tests.yml)
[![License](https://img.shields.io/github/license/ChristophKomenda/python-pironman)](LICENSE)
[![GitHub Release](https://img.shields.io/github/v/release/ChristophKomenda/python-pironman)](https://github.com/ChristophKomenda/python-pironman/releases)

An independent asynchronous Python library for the local
SunFounder Pironman hardware REST API.

Designed for Home Assistant integrations, local monitoring
and independent Python applications.

## Features

- Asynchronous HTTP communication using aiohttp.
- Local REST API access without cloud dependencies.
- Typed device identity and capability metadata.
- Automatic Pironman model detection.
- Optional vendor-provided persistent device identity.
- Structured API, connection and timeout exceptions.
- IPv4 and IPv6 support.
- Externally managed HTTP sessions.
- Hardware monitoring and explicit device controls.
- No Home Assistant dependency.

## Installation

Requires Python 3.12 or newer.

Install from PyPI, preferably in a virtual environment:

    python -m pip install python-pironman

Install a specific version:

    python -m pip install python-pironman==0.2.0

- [PyPI package](https://pypi.org/project/python-pironman/)
- [Initial release v0.1.0](https://github.com/ChristophKomenda/python-pironman/releases/tag/v0.1.0)

## Quick start

Create a Python script using the following example:

    import asyncio
    import aiohttp

    from pironman import PironmanClient


    async def main():
        async with aiohttp.ClientSession() as session:
            client = PironmanClient("192.0.2.10", session)

            info = await client.async_get_device_metadata()
            measurements = await client.async_get_data()

            print(info.name)
            print(info.model)
            print(info.version)
            print(measurements)


    asyncio.run(main())

Replace the example address with the actual Pironman host.

The default REST API port is 34001.

The caller owns the aiohttp ClientSession.
The library never closes externally managed sessions.

## Supported REST endpoints

| Method | Endpoint |
| --- | --- |
| GET | /api/v1.0/get-device-info |
| GET | /api/v1.0/get-data |
| GET | /api/v1.0/get-config |
| GET | /api/v1.0/get-ips |

The network endpoint may not be available on older
firmware versions.

GET methods do not modify hardware settings.
Explicit write methods are documented separately.

## Hardware controls

Version 0.2.0 introduces explicit asynchronous write methods
for fan, RGB and OLED controls.

Examples of supported methods:

    await client.async_set_rgb_brightness(50)
    await client.async_set_oled_enabled(True)
    await client.async_set_fan_mode(3)

These examples change hardware settings.

Always verify device capabilities before performing writes.

See [Write API](docs/write-api.md).

## Device identity and capabilities

Typed device metadata is available through
async_get_device_metadata.

Recognized model identifiers include:

| Model | Recognition | Physical validation |
| --- | --- | --- |
| Pironman 5 | Supported | Not yet tested |
| Pironman 5 Mini | Supported | Not yet tested |
| Pironman 5 Max | Supported | Passed |
| Pironman 5 Pro Max | Supported | Not yet tested |

Model recognition does not establish hardware compatibility.

Capability checks distinguish supported, unsupported
and unknown peripherals.

Examples of vendor capability names include oled,
ws2812 and storage.

Persistent device UID support is optional.

Model identifiers are never used as physical device IDs.
No synthetic persistent hardware identifiers are generated.

See [Device identity](docs/device-identity.md).

## Hardware validation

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

See [Hardware validation](docs/hardware-validation.md).

## Quality and testing

The initial release includes:

- 85 automated tests.
- 100 percent statement coverage.
- Python 3.12, 3.13 and 3.14 CI testing.
- Strict mypy type checking.
- Ruff linting and formatting.
- Real local HTTP integration tests.
- Wheel and source distribution validation.
- Clean package installation testing.
- Automated PyPI Trusted Publishing.

Statement coverage does not guarantee complete
branch coverage or absence of defects.

## Development

Clone the repository:

    git clone https://github.com/ChristophKomenda/python-pironman.git
    cd python-pironman

Create a development environment:

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[test]"

Run the test suite:

    pytest --cov=pironman --cov-report=term-missing

Read hardware data:

    python examples/read_device.py 192.0.2.10

Read typed hardware metadata:

    python examples/read_metadata.py 192.0.2.10

## Documentation

- [Architecture](docs/architecture.md)
- [Device identity](docs/device-identity.md)
- [Hardware validation](docs/hardware-validation.md)
- [Release process](docs/releasing.md)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)

## Ecosystem

- [Pironman Home Assistant HACS integration](https://github.com/ChristophKomenda/pironman5-homeassistant-container)
- [SunFounder Pironman software](https://github.com/sunfounder/pironman5)
- [Upstream device identity proposal](https://github.com/sunfounder/pironman5/pull/130)

The long-term goal is to support an official Home Assistant
Core integration through this standalone library.

This is an independently maintained project.
It is not an official SunFounder or Home Assistant product.

## License

MIT

### Version 0.2.0 validation

- All 15 implemented REST endpoints exercised on two
  physical Pironman 5 Max devices.
- 126 passing automated tests.
- 100 percent statement coverage.
- 20 changed settings successfully restored.
- Fan mode validated using same-value writes.

<!-- github-sponsors:begin -->

## Support open-source development

[![Sponsor on GitHub](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/ChristophKomenda)

If you find this project useful, consider supporting its continued development, testing, documentation and maintenance.

[Become a GitHub Sponsor](https://github.com/sponsors/ChristophKomenda)

Sponsorship is voluntary and helps support sustainable,
local-first open-source development.

<!-- github-sponsors:end -->

### Device identity

The client can retrieve an Ethernet MAC identity candidate
using the existing Pironman REST API:

```python
identity = await client.async_get_device_identity()
```

The implementation uses `mac_eth0` from `get-ips`.

Invalid, multicast and locally administered MAC addresses
are rejected. Missing identity information returns `None`.

This is the configured Ethernet MAC, not a guaranteed
permanent hardware identifier. Consumers should persist
their selected identity and handle identity changes explicitly.

No ARP lookup, SSH connection or vendor software modification
is required.
