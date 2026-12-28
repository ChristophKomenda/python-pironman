"""Known SDK endpoint inventory and evidence mapping."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Endpoint:
    """Describe an implemented SDK endpoint."""

    method: str
    path: str
    sdk_method: str
    live_tests: tuple[str, ...] = ()


ENDPOINTS = (
    Endpoint(
        "GET",
        "get-device-info",
        "async_get_device_info",
        (
            "test_device_info_contract",
            "test_typed_metadata_contract",
            "test_model_recognition",
            "test_capability_metadata",
            "test_capability_semantics",
            "test_metadata_repeatability",
        ),
    ),
    Endpoint(
        "GET",
        "get-data",
        "async_get_data",
        (
            "test_measurement_contract",
            "test_repeated_measurement_reads",
            "test_concurrent_reads",
        ),
    ),
    Endpoint(
        "GET",
        "get-config",
        "async_get_config",
        ("test_configuration_contract", "test_concurrent_reads"),
    ),
    Endpoint(
        "GET",
        "get-ips",
        "async_get_ips",
        (
            "test_optional_network_endpoint",
            "test_ethernet_identity_contract",
            "test_identity_repeatability",
        ),
    ),
    Endpoint("GET", "get-api-info", "async_get_api_info"),
    Endpoint("POST", "set-fan-mode", "async_set_fan_mode"),
    Endpoint("POST", "set-fan-led", "async_set_fan_led"),
    Endpoint("POST", "set-rgb-enable", "async_set_rgb_enabled"),
    Endpoint("POST", "set-rgb-color", "async_set_rgb_color"),
    Endpoint("POST", "set-rgb-brightness", "async_set_rgb_brightness"),
    Endpoint("POST", "set-rgb-style", "async_set_rgb_style"),
    Endpoint("POST", "set-rgb-speed", "async_set_rgb_speed"),
    Endpoint("POST", "set-oled-enable", "async_set_oled_enabled"),
    Endpoint("POST", "set-oled-rotation", "async_set_oled_rotation"),
    Endpoint("POST", "set-oled-pages", "async_set_oled_pages"),
    Endpoint(
        "POST",
        "set-oled-sleep-timeout",
        "async_set_oled_sleep_timeout",
    ),
)


def render_inventory() -> str:
    """Render the declared SDK endpoint inventory."""
    rows = [
        "# SDK endpoint inventory",
        "",
        "Scope: implemented SDK endpoints, not all vendor routes.",
        "",
        "| Method | Endpoint | SDK method | Live read-only tests |",
        "| --- | --- | --- | ---: |",
    ]

    for item in ENDPOINTS:
        rows.append(
            f"| {item.method} | `/api/v1.0/{item.path}` | "
            f"`{item.sdk_method}` | {len(item.live_tests)} |"
        )

    rows.extend(
        [
            "",
            "POST endpoints are not exercised by read-only conformance.",
            "Mapped tests are not proof of execution or success.",
            "",
        ]
    )

    return "\n".join(rows)
