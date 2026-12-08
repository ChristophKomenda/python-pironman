"""Strict configuration comparison for controlled validation."""

from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass

from conformance.write_adapter import (
    EndpointBinding,
    extract_setting,
)
from conformance.write_transaction import (
    Setting,
    same_setting,
)


def strictly_equal(first: object, second: object) -> bool:
    """Compare nested JSON values without bool/int coercion."""

    if type(first) is not type(second):
        return False

    if isinstance(first, dict) and isinstance(second, dict):
        return first.keys() == second.keys() and all(
            strictly_equal(first[key], second[key]) for key in first
        )

    if isinstance(first, list) and isinstance(second, list):
        return len(first) == len(second) and all(
            strictly_equal(left, right)
            for left, right in zip(
                first,
                second,
                strict=True,
            )
        )

    return bool(first == second)


def changed_paths(
    before: Mapping[str, object],
    after: Mapping[str, object],
    prefix: tuple[str, ...] = (),
) -> set[tuple[str, ...]]:
    """Identify changed, added and removed configuration fields."""

    changes: set[tuple[str, ...]] = set()

    for key in before.keys() | after.keys():
        path = (*prefix, key)

        if key not in before or key not in after:
            changes.add(path)
            continue

        left = before[key]
        right = after[key]

        if isinstance(left, dict) and isinstance(right, dict):
            changes.update(changed_paths(left, right, path))

        elif not strictly_equal(left, right):
            changes.add(path)

    return changes


@dataclass(frozen=True)
class GuardResult:
    """Redacted configuration validation result."""

    target_verified: bool
    unexpected_paths: tuple[tuple[str, ...], ...]

    @property
    def passed(self) -> bool:
        return self.target_verified and not self.unexpected_paths


class ConfigurationGuard:
    """Compare observed state against an original snapshot."""

    def __init__(
        self,
        original: Mapping[str, object],
    ) -> None:
        self._original = deepcopy(dict(original))

    def verify(
        self,
        current: Mapping[str, object],
        binding: EndpointBinding,
        expected: Setting,
    ) -> GuardResult:
        """Permit changes only at the selected endpoint path."""

        observed = extract_setting(
            current,
            binding,
        )

        changes = changed_paths(
            self._original,
            current,
        )

        unexpected = changes - {binding.config_path}

        return GuardResult(
            target_verified=same_setting(
                observed,
                expected,
            ),
            unexpected_paths=tuple(sorted(unexpected)),
        )

    def restoration_verified(
        self,
        current: Mapping[str, object],
    ) -> bool:
        """Require complete configuration restoration."""

        return not changed_paths(
            self._original,
            current,
        )
