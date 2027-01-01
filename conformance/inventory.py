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
    Endpoint("POST", "set-temperature-unit", "async_set_temperature_unit"),
    Endpoint("POST", "set-rgb-led-count", "async_set_rgb_led_count"),
    Endpoint("POST", "set-rgb-matrix-enable", "async_set_rgb_matrix_enabled"),
    Endpoint("POST", "set-rgb-matrix-style", "async_set_rgb_matrix_style"),
    Endpoint("POST", "set-rgb-matrix-color", "async_set_rgb_matrix_color"),
    Endpoint("POST", "set-rgb-matrix-color2", "async_set_rgb_matrix_color2"),
    Endpoint("POST", "set-rgb-matrix-brightness", "async_set_rgb_matrix_brightness"),
    Endpoint("POST", "set-rgb-matrix-speed", "async_set_rgb_matrix_speed"),
    Endpoint("POST", "set-oled-disk", "async_set_oled_disk"),
)


# Preview controls are not eligible for transactional write planning.
PREVIEW_WRITE_ENDPOINTS = frozenset(
    {
        "set-temperature-unit",
        "set-rgb-led-count",
        "set-rgb-matrix-enable",
        "set-rgb-matrix-style",
        "set-rgb-matrix-color",
        "set-rgb-matrix-color2",
        "set-rgb-matrix-brightness",
        "set-rgb-matrix-speed",
        "set-oled-disk",
    }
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
            "Nine extended hardware preview routes are excluded from write planning.",
            "",
        ]
    )

    return "\n".join(rows)
