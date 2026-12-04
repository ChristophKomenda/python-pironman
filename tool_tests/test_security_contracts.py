"""Property-based regression tests for API trust boundaries."""

from math import isfinite

from hypothesis import given, settings
from hypothesis import strategies as st

from conformance.contracts import Violation, is_number, validate_payload

JSON_SCALARS = st.one_of(
    st.none(),
    st.booleans(),
    st.integers(),
    st.floats(allow_nan=False, allow_infinity=False),
    st.text(max_size=128),
)

JSON_VALUES = st.recursive(
    JSON_SCALARS,
    lambda children: st.one_of(
        st.lists(children, max_size=5),
        st.dictionaries(
            st.text(max_size=32),
            children,
            max_size=5,
        ),
    ),
    max_leaves=15,
)

READ_ENDPOINTS = st.sampled_from(
    [
        "get-device-info",
        "get-data",
        "get-config",
        "get-ips",
    ]
)


@settings(max_examples=300, derandomize=True, deadline=None)
@given(value=JSON_VALUES)
def test_numeric_type_boundary(value):
    expected = (isinstance(value, int) and not isinstance(value, bool)) or (
        isinstance(value, float) and isfinite(value)
    )

    assert is_number(value) == expected


@settings(max_examples=200, derandomize=True, deadline=None)
@given(value=st.floats(allow_nan=True, allow_infinity=True))
def test_non_finite_number_boundary(value):
    assert is_number(value) == isfinite(value)


@settings(max_examples=300, derandomize=True, deadline=None)
@given(endpoint=READ_ENDPOINTS, payload=JSON_VALUES)
def test_contract_handles_arbitrary_json(endpoint, payload):
    issues = validate_payload(endpoint, payload)

    assert isinstance(issues, list)

    assert all(isinstance(issue, Violation) for issue in issues)

    if not isinstance(payload, dict):
        assert issues == [Violation("$", "expected object")]


@settings(max_examples=200, derandomize=True, deadline=None)
@given(value=JSON_VALUES)
def test_unknown_fields_preserve_compatibility(value):
    baseline = {
        "cpu_temperature": 42.5,
        "cpu_percent": 20,
        "memory_percent": 30,
    }

    extended = {
        **baseline,
        "future_vendor_field": value,
    }

    assert validate_payload("get-data", baseline) == validate_payload(
        "get-data", extended
    )


@settings(max_examples=200, derandomize=True, deadline=None)
@given(value=st.text(max_size=256))
def test_invalid_measurement_does_not_expose_raw_value(value):
    marker = "PRIVATE_PAYLOAD_MARKER:" + value

    issues = validate_payload(
        "get-data",
        {"cpu_temperature": marker},
    )

    assert issues == [Violation("cpu_temperature", "expected finite number")]

    assert marker not in repr(issues)


@settings(max_examples=200, derandomize=True, deadline=None)
@given(value=JSON_VALUES)
def test_device_metadata_type_boundary(value):
    issues = validate_payload(
        "get-device-info",
        {"name": value},
    )

    if value is None or isinstance(value, str):
        assert not issues
    else:
        assert issues == [Violation("name", "expected string")]


@settings(max_examples=200, derandomize=True, deadline=None)
@given(value=JSON_VALUES)
def test_network_metadata_type_boundary(value):
    issues = validate_payload(
        "get-ips",
        {"mac_eth0": value},
    )

    if value is None or isinstance(value, str):
        assert not issues
    else:
        assert issues == [Violation("mac_eth0", "expected string")]
