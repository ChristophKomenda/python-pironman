# Write Conformance

Write conformance is an optional extension to the existing
read-only API validation toolkit.

## Safety principles

- Read-only remains the default.
- All hardware writes require explicit authorization.
- Dry-run mode never permits hardware writes.
- Unknown capabilities must prevent execution.
- A verified recovery snapshot is required.
- Fan mode changes are prohibited.
- Shutdown, reboot and destructive operations are excluded.
- Ambiguous write failures must not trigger blind retries.

## Profiles

| Profile | Scope |
| --- | --- |
| read-only | No hardware writes |
| write-safe | Reversible peripheral configuration |
| write-full | Safe operations and same-value fan mode |

## Transaction lifecycle

The planned execution engine must implement:

1. Verify device identity and capability.
2. Acquire exclusive test access where possible.
3. Persist and verify the original configuration.
4. Validate the proposed operation.
5. Execute the authorized write.
6. Verify configuration readback.
7. Restore the original configuration.
8. Verify restoration.
9. Record the outcome and recovery status.

If restoration fails, further tests must stop.
Recovery information must be retained.

## Implementation status

The policy foundation classifies the eleven established SDK
write-planning endpoints. The nine extended hardware preview routes
are deliberately excluded from planning, transactions and recovery.

It performs no network I/O and does not execute hardware writes.
Authorization checks are not yet integrated with a live executor.
Capability and snapshot evidence must be verified by that executor
rather than accepted as untrusted user assertions.

Live write coverage, rollback and physical compatibility must
not be claimed until independently validated.

## Transaction engine foundation

The transport-independent transaction engine introduces:

- Exclusive recovery journal creation.
- Versioned recovery records.
- Restricted recovery file permissions.
- File and directory synchronization on Linux.
- Strict configuration readback comparison.
- Conditional restoration of the original setting.
- Explicit recovery-required outcomes.
- Retention of recovery evidence after cancellation.
- Protection against overwriting an unexpected setting.

The current engine is tested using simulated devices only.

Production execution is not enabled. The caller must
establish device identity, endpoint-specific validation
and exclusive hardware access.

A persistent journal blocks reuse of the same journal path
until recovery has been resolved. It is not a distributed
device lock.

An interrupted transaction may leave a changed setting.
Automated recovery after process restart is not implemented
yet.

Recovery records can contain device identifiers and settings.
Keep them in a private directory and do not publish them.

## Persistent recovery foundation

The recovery engine validates versioned recovery records,
endpoint-specific configuration values, file ownership,
restricted file permissions and device identity.

An ambiguous write failure retains the recovery journal.
It must not trigger an automatic retry or rollback while
the original vendor request may still be pending.

Recovery requires explicit authorization and independently
established evidence of exclusive device access and resolved
pending requests.

The engine refuses to overwrite an unexpected setting.
Recovery evidence remains available after failed verification
or cancellation.

The recovery directory must be private and trusted.
Record validation is structural, not cryptographic
authentication or tamper protection.

The current implementation uses Linux filesystem primitives
and simulated hardware. The evidence prerequisites are caller
contracts, not independently enforced distributed locks.

Do not expose recovery through a live hardware CLI until
these prerequisites have been implemented and validated.

Same-value fan mode writes remain the only permitted fan
mode operation.

## Hardware adapter foundation

The adapter maps all eleven write endpoints to their
existing typed SDK methods.

Configuration paths and peripheral names are explicit
bindings. They must be established through vendor
documentation and read-only physical inspection.

The adapter verifies:

- Expected device identity candidate.
- Expected normalized hardware model.
- Expected vendor software version.
- Explicit peripheral support.
- Configuration structure and endpoint value contracts.
- Identity and compatibility before and after readback.

No configuration values are silently coerced.

Unknown mappings and unsupported hardware must fail closed.

The current adapter only exposes validated configuration
reads. No hardware write executor is enabled.

The Ethernet identity candidate is not cryptographic
authentication. The vendor API must remain on an authorized,
trusted network.

Test mappings are simulated examples, not confirmed vendor
configuration paths.

Physical mapping verification, exclusive device locking
and transactional SDK write dispatch remain pending.

## Pironman 5 Max profile: vendor software 1.3.21

Read-only inspection of two physical Pironman devices
established the following configuration schema.

Both devices reported vendor software version 1.3.21.

| Endpoint | Configuration path | Required peripheral |
| --- | --- | --- |
| set-fan-mode | system.gpio_fan_mode | gpio_fan_mode |
| set-fan-led | system.gpio_fan_led | gpio_fan_led |
| set-rgb-enable | system.rgb_enable | ws2812 |
| set-rgb-color | system.rgb_color | ws2812 |
| set-rgb-brightness | system.rgb_brightness | ws2812 |
| set-rgb-style | system.rgb_style | ws2812 |
| set-rgb-speed | system.rgb_speed | ws2812 |
| set-oled-enable | system.oled_enable | oled |
| set-oled-rotation | system.oled_rotation | oled |
| set-oled-pages | system.oled_pages | oled |
| set-oled-sleep-timeout | system.oled_sleep_timeout | oled_sleep |

Evidence scope:

- Two physical devices inspected.
- All eleven configuration fields observed.
- All five required peripheral names observed.
- Identical relevant field types on both devices.
- GET requests only.
- No physical configuration changes.
- No raw configuration values published.

The raw model field was unavailable.
SDK-normalized model detection must be verified
separately before enabling live writes.

The physical inspection establishes configuration
structure and advertised capabilities, not successful
write execution or restoration.

The profile is explicitly restricted to model max
and vendor software version 1.3.21.

Unknown models and software versions are rejected.
Additional hardware models require separate evidence.

## Experimental transactional SDK execution

The experimental execution layer connects the existing
hardware profiles, safety policy and transaction engine
to all eleven typed SDK write methods.

It introduces:

- Device-specific local Linux process locks.
- Stable recovery journal paths.
- Private state directory and lock file checks.
- Blocking of new writes while recovery remains pending.
- Hardware profile and identity verification.
- Typed SDK write dispatch.
- Transactional restoration and readback verification.

All execution tests use mocked SDK clients.

The local lock coordinates cooperating processes using
the same trusted state directory and canonical device
identity. It does not coordinate remote hosts,
Home Assistant or the vendor web interface.

External exclusivity and synchronous vendor completion
remain explicitly required caller contracts.

These contracts are not established by setting a
boolean argument. They require independent evidence.

The experimental executor is not wired into the live CLI.

Recovery after ambiguous failures must not proceed
until pending vendor requests have been resolved.

A successful same-value fan write demonstrates API
acceptance and configuration consistency, not a
physical change in cooling behavior.

Do not use the experimental executor against production
hardware until the remaining execution prerequisites
and physical validation have been completed.

## Write conformance planning CLI

The separate command `pironman-write-conformance`
provides read-only planning for future write validation.

Example:

```bash
pironman-write-conformance \
    --host 192.0.2.10 \
    --expected-identity 00:11:22:33:44:55 \
    --profile write-full \
    --state-directory "$HOME/.pironman-write-state" \
    --output write-plan.json
```

Replace the example host and Ethernet identity with
the independently established device information.

All planning is read-only, even without --dry-run.
There is no live write authorization flag.

The planner checks:

- Device identity candidate.
- Normalized hardware model and vendor version.
- Advertised endpoint capabilities.
- Current configuration value contracts.
- Existing device recovery journals.
- Identity and metadata consistency.

The report excludes raw configuration values,
device identity and network addresses.

Report schema version 1 records endpoint eligibility,
blocked operations, excluded operations and recovery
status. Reports are created with restricted permissions
and existing files are never overwritten.

Exit codes:

- 0: planning completed without blocked operations.
- 1: one or more operations blocked.
- 2: invalid command-line arguments.
- 3: planning or report creation failed.
- 130: interrupted.

Eligibility is not successful write conformance.
A plan does not establish external exclusive access,
synchronous vendor completion or physical behavior.

The command currently uses Linux filesystem locks.
All cooperating clients must share the same private
state directory.

Existing read-only conformance behavior is unchanged.

## Device-bound recovery orchestration

The experimental recovery orchestration layer connects
persistent recovery records with the same local device
lock used by transactional write execution.

Read-only recovery inspection distinguishes:

- No pending recovery.
- Original configuration value observed.
- Test target configuration value observed.
- Unexpected configuration state.

Inspection never removes a recovery journal, including
when the original value is observed.

An original value observed during inspection does not
prove that an earlier vendor request cannot still
complete later.

Recovery execution requires explicit authorization,
verified device identity, a supported hardware profile,
exclusive external access and independently established
vendor request completion.

The experimental executor remains unavailable through
the public live CLI.

Current limitations:

- External exclusivity remains a caller prerequisite.
- Vendor request completion semantics remain unverified.
- Identity candidates are not cryptographically authenticated.
- Recovery records do not yet bind the original transaction
  to a specific vendor software version.
- Cross-field configuration side effects require validation.
- Device locking coordinates local cooperating clients only.

These limitations must be addressed before general-purpose
live recovery is enabled.

## Conservative handling of unconfirmed writes

A write without the expected target readback now
retains its recovery journal.

An acknowledged request may still be pending at the
vendor. The transaction must not attempt additional
writes or discard recovery evidence in this situation.

The configuration guard foundation supports strict
comparison of nested configuration snapshots and
identifies unexpected changed, added or removed fields.

It is not yet a complete integration into the live
transaction and recovery lifecycle.

Remaining acceptance criteria are documented in
`v1.0.0-release-readiness.md`.
