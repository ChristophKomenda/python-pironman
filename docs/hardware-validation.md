# Hardware validation

Date: 2026-11-29

Two separate physical Pironman 5 Max devices were tested
using the standalone asynchronous Python client.

| Property | Device A | Device B |
| --- | --- | --- |
| API version | 1.3.21 | 1.3.21 |
| Connection | Local | Remote LAN |
| Device metadata fields | 6 | 6 |
| Measurement fields | 36 | 47 |
| Configuration fields | 1 | 1 |
| Network endpoint | PASS | PASS |
| Persistent UID available | No | No |
| Read-only validation | PASS | PASS |

All four supported GET endpoints worked on both devices.

No hardware configuration was changed.

Persistent device identity remains pending upstream review.

Related: <https://github.com/sunfounder/pironman5/pull/130>

## Version 0.2.0 - Read and write API validation

Validation date: 2026-11-29.

Environment:

- Two separate physical Pironman 5 Max devices.
- Vendor API version 1.3.21 on both devices.
- Local and remote LAN communication.
- Python 3.13.
- python-pironman 0.2.0 development version.

### Endpoint validation

| Endpoint | Device A | Device B |
| --- | --- | --- |
| get-device-info | PASS | PASS |
| get-data | PASS | PASS |
| get-config | PASS | PASS |
| get-ips | PASS | PASS |
| set-rgb-enable | PASS | PASS |
| set-rgb-color | PASS | PASS |
| set-rgb-brightness | PASS | PASS |
| set-rgb-style | PASS | PASS |
| set-rgb-speed | PASS | PASS |
| set-oled-enable | PASS | PASS |
| set-oled-rotation | PASS | PASS |
| set-oled-pages | PASS | PASS |
| set-oled-sleep-timeout | PASS | PASS |
| set-fan-led | PASS | PASS |
| set-fan-mode | PASS (same value) | PASS (same value) |

### Results

- 30 successful physical endpoint checks.
- 20 changed settings successfully restored.
- Two successful same-value fan mode writes.
- All changed values verified through configuration readback.
- Existing read API remains operational.
- 126 automated tests passed.
- 100% statement coverage.

### Limitations

Fan mode was deliberately written using the existing value.
Cooling behavior was not intentionally changed.

Other Pironman hardware variants remain physically unverified.

These results demonstrate API communication and configuration
readback, not exhaustive validation of every possible setting.

No reboot, shutdown or destructive system operations were tested.

## Physical write planning validation

Development validation on 2026-12-09.

Two physical Pironman 5 Max devices running vendor
software version 1.3.21 were inspected using the
experimental read-only write conformance planner.

| Device | Profile | Eligible | Excluded | Blocked |
| --- | --- | ---: | ---: | ---: |
| Device A | write-safe | 10 | 1 | 0 |
| Device A | write-full | 11 | 0 | 0 |
| Device B | write-safe | 10 | 1 | 0 |
| Device B | write-full | 11 | 0 | 0 |

Results:

- Four successful planning profiles.
- Forty-four endpoint planning entries.
- Twenty-two unique device and endpoint combinations.
- Two distinct API-provided Ethernet identity candidates.
- Normalized hardware model detection succeeded.
- Required capabilities and configuration contracts passed.
- No pending recovery journals were reported.
- Four structured schema-version-one reports retained locally.
- Zero physical hardware writes.

This evidence describes development-stage dry-run
eligibility. It is not published-package validation,
live write conformance, physical actuation validation
or proof of successful transactional restoration.

Device identities and raw configuration values are
not included in the published evidence summary.
