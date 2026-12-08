"""Validate local device lock behavior."""

import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from conformance.device_lock import (
    DeviceBusyError,
    device_key,
    device_lock,
)


def test_device_key_is_stable() -> None:
    assert device_key("device-a") == device_key("device-a")
    assert device_key("device-a") != device_key("device-b")
    assert len(device_key("device-a")) == 64


def test_empty_identity_denied() -> None:
    with pytest.raises(ValueError):
        device_key("")


def test_same_device_locked(tmp_path: Path) -> None:
    directory = tmp_path / "state"

    with device_lock(directory, "device-a"):
        with pytest.raises(DeviceBusyError):
            with device_lock(directory, "device-a"):
                pytest.fail("Unexpected duplicate lock")


def test_different_devices_independent(
    tmp_path: Path,
) -> None:
    directory = tmp_path / "state"

    with device_lock(directory, "device-a") as first:
        with device_lock(directory, "device-b") as second:
            assert first != second


def test_lock_released_after_exception(
    tmp_path: Path,
) -> None:
    directory = tmp_path / "state"

    with pytest.raises(RuntimeError):
        with device_lock(directory, "device-a"):
            raise RuntimeError("Simulated failure")

    with device_lock(directory, "device-a"):
        pass


def test_permissions(tmp_path: Path) -> None:
    directory = tmp_path / "state"

    with device_lock(directory, "device-a"):
        lock = directory / f"{device_key('device-a')}.lock"

        assert stat.S_IMODE(lock.stat().st_mode) == 0o600

    assert lock.exists()
    assert stat.S_IMODE(directory.stat().st_mode) == 0o700


def test_public_directory_denied(tmp_path: Path) -> None:
    directory = tmp_path / "state"
    directory.mkdir()
    directory.chmod(0o755)

    with pytest.raises(PermissionError):
        with device_lock(directory, "device-a"):
            pytest.fail("Unsafe directory accepted")


def test_symlink_lock_denied(tmp_path: Path) -> None:
    directory = tmp_path / "state"
    directory.mkdir(mode=0o700)

    target = tmp_path / "target"
    target.write_text("unchanged")

    lock = directory / f"{device_key('device-a')}.lock"
    lock.symlink_to(target)

    with pytest.raises(OSError):
        with device_lock(directory, "device-a"):
            pytest.fail("Symlink accepted")

    assert target.read_text() == "unchanged"


def test_cross_process_lock(tmp_path: Path) -> None:
    directory = tmp_path / "state"

    script = """
import sys
from pathlib import Path
from conformance.device_lock import device_lock, DeviceBusyError

try:
    with device_lock(Path(sys.argv[1]), "device-a"):
        sys.exit(1)
except DeviceBusyError:
    sys.exit(0)
"""

    with device_lock(directory, "device-a"):
        result = subprocess.run(
            [sys.executable, "-c", script, str(directory)],
            env=os.environ.copy(),
            capture_output=True,
            timeout=10,
            check=False,
        )

    assert result.returncode == 0, result.stderr.decode()


def test_recovery_path_is_stable(tmp_path: Path) -> None:
    directory = tmp_path / "state"

    with device_lock(directory, "device-a") as first:
        first.write_text("pending recovery")

    with device_lock(directory, "device-a") as second:
        assert first == second
        assert second.read_text() == "pending recovery"
