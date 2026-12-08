"""Explicit hardware mappings for write conformance."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Final, cast

from conformance.write_contracts import validate_write_value
from conformance.write_transaction import Setting
from pironman import PironmanClient

SDK_METHODS: Final = MappingProxyType(
    {
        "set-fan-mode": "async_set_fan_mode",
        "set-fan-led": "async_set_fan_led",
        "set-rgb-enable": "async_set_rgb_enabled",
        "set-rgb-color": "async_set_rgb_color",
        "set-rgb-brightness": "async_set_rgb_brightness",
        "set-rgb-style": "async_set_rgb_style",
        "set-rgb-speed": "async_set_rgb_speed",
        "set-oled-enable": "async_set_oled_enabled",
        "set-oled-rotation": "async_set_oled_rotation",
        "set-oled-pages": "async_set_oled_pages",
        "set-oled-sleep-timeout": "async_set_oled_sleep_timeout",
    }
)


@dataclass(frozen=True, slots=True)
class EndpointBinding:
    """An explicitly established hardware configuration mapping."""

    endpoint: str
    config_path: tuple[str, ...]
    peripheral: str

    def __post_init__(self) -> None:
        """Reject incomplete or unsupported mappings."""
        if self.endpoint not in SDK_METHODS:
            raise ValueError("Unsupported write endpoint")

        if not self.config_path or not all(
            isinstance(part, str) and part.strip() for part in self.config_path
        ):
            raise ValueError("Explicit configuration path required")

        if not self.peripheral.strip():
            raise ValueError("Explicit peripheral required")


def extract_setting(
    config: Mapping[str, object],
    binding: EndpointBinding,
) -> Setting:
    """Read an explicitly mapped setting without coercion."""
    current: object = config

    for key in binding.config_path:
        if not isinstance(current, Mapping):
            raise ValueError("Invalid configuration structure")

        if key not in current:
            raise ValueError("Missing configuration field")

        current = current[key]

    validate_write_value(binding.endpoint, current)

    if isinstance(current, list):
        return list(current)

    return cast(Setting, current)


@dataclass(frozen=True, slots=True)
class HardwareAdapter:
    """Prepare SDK-backed configuration reads.

    This adapter intentionally exposes no hardware write executor.
    """

    client: PironmanClient
    binding: EndpointBinding
    expected_identity: str
    expected_model: str
    expected_version: str

    def __post_init__(self) -> None:
        """Require an explicit compatibility boundary."""
        if not all(
            value.strip()
            for value in (
                self.expected_identity,
                self.expected_model,
                self.expected_version,
            )
        ):
            raise ValueError("Explicit hardware identity required")

    async def verify_device(self) -> None:
        """Verify identity, model, version and peripheral support."""
        identity = await self.client.async_get_device_identity()

        if identity != self.expected_identity:
            raise PermissionError("Device identity mismatch")

        metadata = await self.client.async_get_device_metadata()

        if metadata.model != self.expected_model:
            raise PermissionError("Device model mismatch")

        if metadata.version != self.expected_version:
            raise PermissionError("Device software mismatch")

        if metadata.supports(self.binding.peripheral) is not True:
            raise PermissionError("Peripheral support not confirmed")

    async def read(self) -> Setting:
        """Read a validated setting from the expected device."""
        await self.verify_device()

        config = await self.client.async_get_config()
        value = extract_setting(config, self.binding)

        await self.verify_device()

        return value
