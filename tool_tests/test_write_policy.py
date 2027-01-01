"""Regression tests for write authorization boundaries."""

from dataclasses import replace

import pytest

from conformance.inventory import ENDPOINTS, PREVIEW_WRITE_ENDPOINTS
from conformance.write_policy import (
    WRITE_RULES,
    WriteAuthorization,
    WriteProfile,
    WriteRisk,
    authorize_write,
)

SAFE = WriteAuthorization(
    profile=WriteProfile.WRITE_SAFE,
    allow_writes=True,
    dry_run=False,
)

FULL = replace(SAFE, profile=WriteProfile.WRITE_FULL)


def test_inventory_complete() -> None:
    expected = {endpoint.path for endpoint in ENDPOINTS if endpoint.method == "POST"}
    assert PREVIEW_WRITE_ENDPOINTS.isdisjoint(WRITE_RULES)
    assert set(WRITE_RULES) | PREVIEW_WRITE_ENDPOINTS == expected
    assert len(WRITE_RULES) == 11


@pytest.mark.parametrize("endpoint", list(WRITE_RULES))
def test_default_denies_every_write(endpoint: str) -> None:
    with pytest.raises(PermissionError):
        authorize_write(endpoint, WriteAuthorization())


@pytest.mark.parametrize(
    "endpoint",
    [endpoint for endpoint in WRITE_RULES if endpoint != "set-fan-mode"],
)
def test_safe_profile_reversible_operations(endpoint: str) -> None:
    rule = authorize_write(
        endpoint,
        SAFE,
        capability_confirmed=True,
        snapshot_verified=True,
    )
    assert rule.risk is WriteRisk.REVERSIBLE
    assert rule.requires_snapshot
    assert rule.requires_readback
    assert rule.requires_restore_verification


@pytest.mark.parametrize(
    "authorization",
    [
        replace(SAFE, allow_writes=False),
        replace(SAFE, dry_run=True),
        replace(SAFE, profile=WriteProfile.READ_ONLY),
    ],
)
def test_permission_required(
    authorization: WriteAuthorization,
) -> None:
    with pytest.raises(PermissionError):
        authorize_write(
            "set-rgb-brightness",
            authorization,
            capability_confirmed=True,
            snapshot_verified=True,
        )


def test_capability_required() -> None:
    with pytest.raises(PermissionError):
        authorize_write(
            "set-rgb-brightness",
            SAFE,
            snapshot_verified=True,
        )


def test_snapshot_required() -> None:
    with pytest.raises(PermissionError):
        authorize_write(
            "set-rgb-brightness",
            SAFE,
            capability_confirmed=True,
        )


def test_safe_profile_denies_fan_mode() -> None:
    with pytest.raises(PermissionError):
        authorize_write(
            "set-fan-mode",
            SAFE,
            capability_confirmed=True,
            snapshot_verified=True,
            same_value=True,
        )


def test_full_profile_denies_changed_fan_mode() -> None:
    with pytest.raises(PermissionError):
        authorize_write(
            "set-fan-mode",
            FULL,
            capability_confirmed=True,
            snapshot_verified=True,
        )


def test_full_profile_allows_same_value_fan_mode() -> None:
    rule = authorize_write(
        "set-fan-mode",
        FULL,
        capability_confirmed=True,
        snapshot_verified=True,
        same_value=True,
    )
    assert rule.risk is WriteRisk.SAME_VALUE_ONLY


@pytest.mark.parametrize(
    "endpoint",
    ["shutdown", "reboot", "delete-logs", "unknown", *sorted(PREVIEW_WRITE_ENDPOINTS)],
)
def test_unsupported_operations_denied(endpoint: str) -> None:
    with pytest.raises(ValueError):
        authorize_write(endpoint, FULL)
