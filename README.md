# Python Pironman

An independent asynchronous Python library for the local
SunFounder Pironman hardware REST API.

## Project goals

- Asynchronous HTTP communication using aiohttp.
- Typed device metadata and hardware capabilities.
- Read-only monitoring as the initial implementation.
- Support for externally managed HTTP sessions.
- Consistent API error handling.
- Automated tests and hardware validation.
- Reusable by Home Assistant and other Python applications.

## Status

Version 0.1.0 is prepared for initial publication on PyPI.

Physical hardware validation has been completed on two Pironman 5 Max devices running API version 1.3.21.

Recognition of other Pironman models does not establish verified hardware compatibility.

This project is independently maintained and is not an
official SunFounder or Home Assistant integration.

## Usage

Install the development package in a virtual environment:

    pip install -e .

Read basic device information:

    python examples/read_device.py 192.0.2.10

Replace the example address with the actual Pironman host.

The caller owns the aiohttp ClientSession.
The library never closes externally managed sessions.

### Supported endpoints

- GET /api/v1.0/get-device-info
- GET /api/v1.0/get-data
- GET /api/v1.0/get-config
- GET /api/v1.0/get-ips

The initial implementation is read-only.
No Home Assistant dependency is required.

The network endpoint is optional on older API versions.
Persistent device identity remains pending upstream review.

## Device identity and capabilities

Read typed device metadata using:

    python examples/read_metadata.py 192.0.2.10

Persistent device UID support is optional.

Model identifiers are never used as physical device IDs.
Missing capability information is represented as unknown.

See [Device identity](docs/device-identity.md).

## Related projects

- [Pironman HACS integration](https://github.com/ChristophKomenda/pironman5-homeassistant-container)
- [SunFounder Pironman software](https://github.com/sunfounder/pironman5)
- [Upstream device identity proposal](https://github.com/sunfounder/pironman5/pull/130)

## License

MIT
