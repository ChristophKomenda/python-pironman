# Hardware validation

Date: 2026-11-29

Two separate physical Pironman 5 Max devices were tested
using the standalone asynchronous Python client.

| Property | Device A | Device B |
|---|---|---|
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

Related: https://github.com/sunfounder/pironman5/pull/130
