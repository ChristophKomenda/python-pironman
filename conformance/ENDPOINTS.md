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

POST endpoints are not exercised by read-only conformance.
Mapped tests are not proof of execution or success.
