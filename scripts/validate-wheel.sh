#!/usr/bin/env bash

set -euo pipefail

WHEEL=$(realpath "$1")
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

python -m venv "$WORK/venv"

PY="$WORK/venv/bin/python"
BIN="$WORK/venv/bin"

if [ -n "${PIRONMAN_CI_LOCK_DIR:-}" ]; then
    VERSION=$("$PY" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')

    "$PY" -m pip install --require-hashes --only-binary=:all: \
        -r "$PIRONMAN_CI_LOCK_DIR/runtime-py$VERSION.txt"

    "$PY" -m pip install --no-deps "$WHEEL"
else
    "$PY" -m pip install "$WHEEL"
fi

(
    cd "$WORK"

    "$PY" - <<'PY'
import importlib.util
from importlib.metadata import version

from pironman import PironmanClient, PironmanDeviceInfo

assert importlib.util.find_spec("pytest") is None

print("Installed SDK:", version("python-pironman"))
print("PASS: No mandatory pytest dependency")

from pironman import numeric_measurement

assert numeric_measurement(0) == 0
assert numeric_measurement(45.5) == 45.5
assert numeric_measurement(10**400) == 10**400
assert numeric_measurement(True) is None
assert numeric_measurement(float("nan")) is None

print("PASS: Installed numeric measurement contract")

PY

    "$BIN/pironman-conformance" --help
    "$BIN/pironman-report" --help
    "$BIN/pironman-compatibility" --help
    "$BIN/pironman-write-conformance" --help
    "$BIN/pironman-write-compatibility" --help
)

if [ -n "${PIRONMAN_CI_LOCK_DIR:-}" ]; then
    "$PY" -m pip install --require-hashes --only-binary=:all: \
        -r "$PIRONMAN_CI_LOCK_DIR/conformance-py$VERSION.txt"
else
    "$PY" -m pip install "$WHEEL[conformance]"
fi

(
    cd "$WORK"

    "$BIN/pironman-conformance" --version

    "$PY" - <<'PY'
import importlib.util
from pathlib import Path

import conformance

package = Path(conformance.__file__).parent

assert importlib.util.find_spec("pytest") is not None
assert importlib.util.find_spec("pytest_asyncio") is not None

for name in (
    "cli.py",
    "conftest.py",
    "test_live_api.py",
    "report.py",
    "compatibility.py",
):
    assert (package / name).is_file()

print("PASS: Complete installed conformance toolkit")
PY

    "$PY" -m pip check
)

echo "=== WHEEL SMOKE TEST PASSED ==="
