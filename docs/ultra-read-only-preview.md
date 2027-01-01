# Ultra read-only preview

Experimental feature in SDK 1.1.0; not a hardware-validated compatibility claim.

- Recognize explicit `pironman5-ultra` and the vendor's legacy `ups` variant.
- `PironmanClient.async_get_api_info()` explicitly requests the optional
  `get-api-info` route; older dashboards may return the existing API error.
  No additional request is made by existing client methods.
- `power_measurements(data, supported=True)` accepts explicitly reported
  PiPower 5 capabilities only. Voltage/current are normalized from mV/mA;
  input/output watts are derived from paired valid measurements. Unknown or
  missing values are omitted; the battery current can be signed.

Vendor references: [product variants](https://github.com/sunfounder/pironman5/blob/v1/variants/products.py),
[dashboard API](https://github.com/sunfounder/pm_dashboard/blob/v2/dashboard_api.md),
[official HA integration](https://github.com/sunfounder/home-assistant-addon).
Extended diagnostics remain separate from this preview:
[pm_auto #31](https://github.com/sunfounder/pm_auto/pull/31).

Validation before graduating this feature from experimental status: full CI, verify actual supported capabilities and units
on Ultra/PiPower 5 hardware, and regress existing Max/Pro Max devices.
No firmware, configuration, shutdown or charging controls are added.
