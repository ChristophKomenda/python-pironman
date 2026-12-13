"""Generate a hash-pinned requirement for a local wheel."""

import argparse
import hashlib
from pathlib import Path


def main() -> None:
    """Emit an immutable local wheel requirement."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    args = parser.parse_args()

    wheel = args.wheel.resolve(strict=True)

    if not wheel.is_file() or wheel.suffix != ".whl":
        parser.error("Expected a local wheel file")

    with wheel.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()

    print(f"{wheel.as_uri()} --hash=sha256:{digest}")


if __name__ == "__main__":
    main()
