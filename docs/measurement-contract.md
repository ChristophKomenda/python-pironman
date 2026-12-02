# Numeric measurement contract

The SDK provides an optional public numeric_measurement helper.

## Accepted values

- Integers, including arbitrary-size counters.
- Finite floating-point numbers.
- Zero and negative values.

Accepted readings preserve their original numeric type.

## Rejected values

- Booleans.
- Missing values.
- NaN and infinity.
- Numeric strings.
- Containers and unsupported objects.

Invalid readings return None.

## Compatibility

Validation is opt-in and does not modify raw API responses.

Boolean telemetry, nested storage information and future
vendor fields remain available through async_get_data().

Consumers remain responsible for metric-specific ranges,
units and availability semantics.

Adoption in Home Assistant integrations requires separate
dependency and compatibility validation.
