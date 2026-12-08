"""Linux process-level locking for cooperating toolkit clients."""

import fcntl
import hashlib
import os
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


class DeviceBusyError(RuntimeError):
    """Another toolkit transaction holds the device lock."""


def device_key(identity: str) -> str:
    """Derive a stable filesystem-safe device key."""
    if not identity.strip():
        raise ValueError("Device identity required")

    return hashlib.sha256(identity.encode("utf-8")).hexdigest()


def verify_private_directory(directory: Path) -> None:
    """Require a private directory owned by the current user."""
    directory.mkdir(
        mode=0o700,
        parents=False,
        exist_ok=True,
    )

    metadata = directory.lstat()

    if not stat.S_ISDIR(metadata.st_mode):
        raise PermissionError("Invalid state directory")

    if metadata.st_uid != os.getuid():
        raise PermissionError("Unexpected directory owner")

    if stat.S_IMODE(metadata.st_mode) != 0o700:
        raise PermissionError("Private state directory required")


@contextmanager
def device_lock(
    directory: Path,
    identity: str,
) -> Iterator[Path]:
    """Acquire a non-blocking local device lock.

    All cooperating clients must use the same trusted directory.
    Lock files remain present to prevent inode replacement races.
    """
    verify_private_directory(directory)

    key = device_key(identity)

    lock_path = directory / f"{key}.lock"
    journal_path = directory / f"{key}.recovery.json"

    fd = os.open(
        lock_path,
        os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK,
        0o600,
    )

    try:
        metadata = os.fstat(fd)

        if not stat.S_ISREG(metadata.st_mode):
            raise PermissionError("Invalid lock file")

        if metadata.st_uid != os.getuid():
            raise PermissionError("Unexpected lock owner")

        if stat.S_IMODE(metadata.st_mode) != 0o600:
            raise PermissionError("Unsafe lock permissions")

        if metadata.st_nlink != 1:
            raise PermissionError("Unexpected lock file links")

        try:
            fcntl.flock(
                fd,
                fcntl.LOCK_EX | fcntl.LOCK_NB,
            )
        except BlockingIOError as exc:
            raise DeviceBusyError("Device is already locked") from exc

        try:
            yield journal_path
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)

    finally:
        os.close(fd)
