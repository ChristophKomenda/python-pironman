# Write API

Version 0.2.0 introduces explicit hardware control methods.

Supported controls:

- GPIO fan mode and LED mode.
- RGB enable, color, brightness, style and speed.
- OLED enable, rotation, pages and sleep timeout.

Typed methods validate their arguments.

The lower-level async_post method restricts endpoint names
but leaves payload validation to the caller.

Applications must check hardware capabilities before
performing writes.

Writes are never performed automatically during setup
or discovery.

No automatic retry is performed after a write failure.
A timeout does not guarantee that the hardware operation
was unsuccessful.

Shutdown, reboot, log deletion and other system operations
are not supported in this release.

The existing read API remains backward compatible.

Physical write validation was completed on two Pironman 5 Max devices.
Automated HTTP tests use a local test server.

See [Hardware validation](hardware-validation.md).

## Extended hardware controls (development preview)

**Experimental in the stable SDK 1.1.0.** Stable package status does not establish physical compatibility for these controls.

These explicitly invoked methods expose nine additional vendor routes.
They are contract-tested offline, not physically validated. Applications
must check the firmware version, hardware capabilities and available
configuration before using them. They are not enabled during discovery
and are excluded from write planning, transaction execution and recovery.

| SDK method | Argument |
| --- | --- |
| `async_set_temperature_unit` | `C` or `F` (case-insensitive) |
| `async_set_rgb_led_count` | Positive integer; check device-specific limits |
| `async_set_rgb_matrix_enabled` | Boolean |
| `async_set_rgb_matrix_style` | Vendor effect name |
| `async_set_rgb_matrix_color` | Primary `#RRGGBB` color |
| `async_set_rgb_matrix_color2` | Secondary `#RRGGBB` color |
| `async_set_rgb_matrix_brightness` | Integer 0–100 |
| `async_set_rgb_matrix_speed` | Integer 0–100 |
| `async_set_oled_disk` | Vendor-reported disk name, `total`, or `None` |

RGB matrix effects: `solid`, `breathing`, `rainbow`,
`rainbow_reverse`, `spin`, `dual_spin`, `rainbow_spin`, `shift_spin`.

The vendor marks the OLED disk-selection route as deprecated; it is
provided for compatibility with firmware that still supports it.
`None` requests aggregate disk usage. This is a display setting only.
Temperature-unit selection changes the device configuration; it does not
perform SDK-side conversion of measurements.

Vendor references: [dashboard routes](https://github.com/sunfounder/pm_dashboard/blob/869dbf156692b57cfe9faaeb3c4c4de795531f50/pm_dashboard/pm_dashboard.py),
[CLI validation](https://github.com/sunfounder/pironman5/blob/6cafa9195733ed734b58afaa02aede8cc2705431/pironman5/_cli.py),
[matrix effects](https://github.com/sunfounder/pm_auto/tree/f3aadd814aad8778caa4c1cf9864b24f9730354f/pm_auto/addons/rgb_matrix/effects).
