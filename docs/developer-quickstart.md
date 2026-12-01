# Developer quick start

Build your first local-first Pironman application
without changing hardware settings.

## Before you start

You need:

- Python 3.12 or newer.
- Running SunFounder Pironman software.
- An authorized, reachable Pironman REST API.
- A trusted local network connection.

The default API port is 34001.

## Install

Create an isolated Python environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install python-pironman==0.4.0
```

On Windows, activate the environment using
the appropriate activation script for your shell.

## Read your first measurements

Save the following as `read_pironman.py`.

```python
import asyncio
import sys

import aiohttp

from pironman import (
    PironmanClient,
    PironmanError,
)


async def main():
    if len(sys.argv) != 2:
        print("Usage: python read_pironman.py HOST")
        return 2

    host = sys.argv[1]

    async with aiohttp.ClientSession() as session:
        client = PironmanClient(host, session)

        try:
            info = await client.async_get_device_metadata()
            measurements = await client.async_get_data()
        except PironmanError:
            print(
                "Could not read the Pironman API. "
                "Check the device address, API port, "
                "software and network connection."
            )
            return 1

        print("Connected to Pironman")
        print("Name:", info.name)
        print("Model:", info.model)
        print("Software version:", info.version)
        print("Measurements:", measurements)

    return 0


raise SystemExit(asyncio.run(main()))
```

Run the script with your device address:

```bash
python read_pironman.py 192.0.2.10
```

Replace the example address with the actual address
of your authorized Pironman device.

This example only reads device information and data.
It does not modify hardware settings.

The application owns the HTTP session and closes it
after use.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Import fails | Confirm the package is installed in the active Python environment |
| Cannot connect | Check the device address, running Pironman software and API port |
| Request times out | Check network connectivity, API responsiveness and workload |
| Unexpected response | Check the vendor software version and API compatibility |
| Missing measurements | Confirm the hardware and corresponding API fields exist |
| Unknown model or capabilities | Treat unverified capabilities as unknown |

A read-only API reachability check:

```bash
curl http://192.0.2.10:34001/api/v1.0/get-device-info
```

Replace the example address before running it.

Do not expose the vendor API to the public internet.

## Build a reliable application

- Keep an appropriate polling interval.
- Handle SDK errors without discarding valid previous state.
- Distinguish missing measurements from zero values.
- Treat unknown hardware capabilities as unknown.
- Verify device identity before sensitive operations.
- Keep HTTP session lifecycle under application control.

A timeout during a hardware write does not establish
whether the operation succeeded.

Do not blindly retry ambiguous hardware writes.
Read the relevant hardware state first, where supported.

## Choose your next step

| Goal | Documentation |
| --- | --- |
| Understand application architecture | [Architecture](architecture.md) |
| Work with device identity | [Device identity](device-identity.md) |
| Control supported hardware | [Write API](write-api.md) |
| Validate hardware compatibility | [Conformance toolkit](../conformance/README.md) |
| Compare vendor releases | [Compatibility workflow](../conformance/COMPATIBILITY.md) |

## Share your results

Successful integrations and hardware validation
reports are welcome.

[Open an issue](https://github.com/ChristophKomenda/python-pironman/issues)

Redact private addresses, device identifiers, credentials
and sensitive measurements before sharing output.
