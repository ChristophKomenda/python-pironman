# SDK endpoint inventory

Scope: implemented SDK endpoints, not all vendor routes.

| Method | Endpoint | SDK method | Live read-only tests |
| --- | --- | --- | ---: |
| GET | `/api/v1.0/get-device-info` | `async_get_device_info` | 6 |
| GET | `/api/v1.0/get-data` | `async_get_data` | 3 |
| GET | `/api/v1.0/get-config` | `async_get_config` | 2 |
| GET | `/api/v1.0/get-ips` | `async_get_ips` | 3 |
| GET | `/api/v1.0/get-api-info` | `async_get_api_info` | 0 |
| POST | `/api/v1.0/set-fan-mode` | `async_set_fan_mode` | 0 |
| POST | `/api/v1.0/set-fan-led` | `async_set_fan_led` | 0 |
| POST | `/api/v1.0/set-rgb-enable` | `async_set_rgb_enabled` | 0 |
| POST | `/api/v1.0/set-rgb-color` | `async_set_rgb_color` | 0 |
| POST | `/api/v1.0/set-rgb-brightness` | `async_set_rgb_brightness` | 0 |
| POST | `/api/v1.0/set-rgb-style` | `async_set_rgb_style` | 0 |
| POST | `/api/v1.0/set-rgb-speed` | `async_set_rgb_speed` | 0 |
| POST | `/api/v1.0/set-oled-enable` | `async_set_oled_enabled` | 0 |
| POST | `/api/v1.0/set-oled-rotation` | `async_set_oled_rotation` | 0 |
| POST | `/api/v1.0/set-oled-pages` | `async_set_oled_pages` | 0 |
| POST | `/api/v1.0/set-oled-sleep-timeout` | `async_set_oled_sleep_timeout` | 0 |
| POST | `/api/v1.0/set-temperature-unit` | `async_set_temperature_unit` | 0 |
| POST | `/api/v1.0/set-rgb-led-count` | `async_set_rgb_led_count` | 0 |
| POST | `/api/v1.0/set-rgb-matrix-enable` | `async_set_rgb_matrix_enabled` | 0 |
| POST | `/api/v1.0/set-rgb-matrix-style` | `async_set_rgb_matrix_style` | 0 |
| POST | `/api/v1.0/set-rgb-matrix-color` | `async_set_rgb_matrix_color` | 0 |
| POST | `/api/v1.0/set-rgb-matrix-color2` | `async_set_rgb_matrix_color2` | 0 |
| POST | `/api/v1.0/set-rgb-matrix-brightness` | `async_set_rgb_matrix_brightness` | 0 |
| POST | `/api/v1.0/set-rgb-matrix-speed` | `async_set_rgb_matrix_speed` | 0 |
| POST | `/api/v1.0/set-oled-disk` | `async_set_oled_disk` | 0 |

POST endpoints are not exercised by read-only conformance.
Mapped tests are not proof of execution or success.
Nine extended hardware preview routes are excluded from write planning.
