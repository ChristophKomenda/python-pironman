"""Read Pironman information without changing hardware."""

import argparse
import asyncio

import aiohttp

from pironman import PironmanClient, PironmanError


async def main() -> None:
    """Read device metadata and measurements."""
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

        info = await client.async_get_device_info()
        data = await client.async_get_data()
        config = await client.async_get_config()

        print("Model:", info.get("name", "Unknown"))
        print("Version:", info.get("version", "Unknown"))
        print("Device information fields:", len(info))
        print("Measurement fields:", len(data))
        print("Configuration fields:", len(config))

        print("Device UID available:", bool(info.get("device_uid")))

        try:
            ips = await client.async_get_ips()
            print("Network endpoint:", type(ips).__name__)
        except PironmanError:
            print("Optional network endpoint unavailable")

        print("Read-only hardware validation: PASS")


if __name__ == "__main__":
    asyncio.run(main())
