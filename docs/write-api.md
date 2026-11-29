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
