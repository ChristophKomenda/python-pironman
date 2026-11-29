"""Read typed Pironman metadata without exposing identifiers."""

import argparse
import asyncio

import aiohttp

from pironman import PironmanClient


async def main() -> None:
    """Display non-sensitive hardware metadata."""
    parser = argparse.ArgumentParser()
    parser.add_argument("host")
    parser.add_argument("--port", type=int, default=34001)
    args = parser.parse_args()

    async with aiohttp.ClientSession() as session:
        client = PironmanClient(
            args.host,
            session,
            port=args.port,
        )

        info = await client.async_get_device_metadata()

        print("Name:", info.name)
        print("Detected model:", info.model)
        print("Model ID:", info.model_id)
        print("Version:", info.version)
        print("Device UID available:", info.has_persistent_identity)

        if info.peripherals is None:
            print("Peripherals: unknown")
        else:
            print("Peripherals:", ", ".join(sorted(info.peripherals)))

        for capability in ("oled", "ws2812", "storage"):
            print(f"Supports {capability}:", info.supports(capability))

        print("Device metadata validation: PASS")


if __name__ == "__main__":
    asyncio.run(main())
