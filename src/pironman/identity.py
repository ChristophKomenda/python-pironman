"""Resolve device identity from vendor-provided network metadata."""

import re
from collections.abc import Mapping

_MAC_PATTERN = re.compile(
    r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}"
)


def normalize_mac(value: object) -> str | None:
    """Return a globally administered unicast MAC, if valid."""
    if not isinstance(value, str):
        return None

    mac = value.strip().lower().replace("-", ":")

    if not _MAC_PATTERN.fullmatch(mac):
        return None

    if mac == "00:00:00:00:00:00":
        return None

    first_octet = int(mac[:2], 16)

    # Reject multicast and locally administered addresses.
    if first_octet & 0x03:
        return None

    return mac


def extract_device_identity(data: object) -> str | None:
    """Return the configured Ethernet MAC as an identity candidate.

    This is not a permanent hardware identifier. Never fall back
    automatically to WLAN or virtual network interfaces.
    """
    if not isinstance(data, Mapping):
        return None

    return normalize_mac(data.get("mac_eth0"))
