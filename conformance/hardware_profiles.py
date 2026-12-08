"""Explicit hardware profiles based on observed API schemas."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Final

from conformance.write_adapter import EndpointBinding
from pironman.device import PironmanDeviceInfo


@dataclass(frozen=True, slots=True)
class HardwareProfile:
    """Version-specific hardware configuration mapping."""

    model: str
    version: str
    bindings: Mapping[str, EndpointBinding]

    def get_binding(
        self,
        endpoint: str,
        metadata: PironmanDeviceInfo,
    ) -> EndpointBinding:
        """Resolve a binding only for explicitly compatible hardware."""

        if metadata.model != self.model:
            raise PermissionError("Hardware model mismatch")

        if metadata.version != self.version:
            raise PermissionError("Vendor software mismatch")

        binding = self.bindings.get(endpoint)

        if binding is None:
            raise ValueError("Unsupported profile endpoint")

        if metadata.supports(binding.peripheral) is not True:
            raise PermissionError("Hardware capability not confirmed")

        return binding


MAX_BINDINGS: Final = MappingProxyType(
    {
        endpoint: EndpointBinding(
            endpoint=endpoint,
            config_path=("system", field),
            peripheral=peripheral,
        )
        for endpoint, field, peripheral in (
            (
                "set-fan-mode",
                "gpio_fan_mode",
                "gpio_fan_mode",
            ),
            (
                "set-fan-led",
                "gpio_fan_led",
                "gpio_fan_led",
            ),
            (
                "set-rgb-enable",
                "rgb_enable",
                "ws2812",
            ),
            (
                "set-rgb-color",
                "rgb_color",
                "ws2812",
            ),
            (
                "set-rgb-brightness",
                "rgb_brightness",
                "ws2812",
            ),
            (
                "set-rgb-style",
                "rgb_style",
                "ws2812",
            ),
            (
                "set-rgb-speed",
                "rgb_speed",
                "ws2812",
            ),
            (
                "set-oled-enable",
                "oled_enable",
                "oled",
            ),
            (
                "set-oled-rotation",
                "oled_rotation",
                "oled",
            ),
            (
                "set-oled-pages",
                "oled_pages",
                "oled",
            ),
            (
                "set-oled-sleep-timeout",
                "oled_sleep_timeout",
                "oled_sleep",
            ),
        )
    }
)

MAX_1_3_21: Final = HardwareProfile(
    model="max",
    version="1.3.21",
    bindings=MAX_BINDINGS,
)

PROFILES: Final = MappingProxyType(
    {
        ("max", "1.3.21"): MAX_1_3_21,
    }
)


def resolve_hardware_profile(
    metadata: PironmanDeviceInfo,
) -> HardwareProfile:
    """Reject unknown models and vendor software versions."""

    if metadata.model is None or metadata.version is None:
        raise PermissionError("Incomplete hardware metadata")

    profile = PROFILES.get((metadata.model, metadata.version))

    if profile is None:
        raise PermissionError("Unverified hardware profile")

    return profile
