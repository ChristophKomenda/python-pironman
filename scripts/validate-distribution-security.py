"""Validate allowed Python distribution contents."""

import sys
import tarfile
import zipfile
from pathlib import Path, PurePosixPath

ALLOWED_SDIST_ROOTS = {
    ".gitignore",
    "src",
    "conformance",
    "tests",
    "tool_tests",
    "scripts",
    "docs",
    "LICENSE",
    "README.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "pyproject.toml",
    "PKG-INFO",
}

FORBIDDEN = {
    ".git",
    ".env",
    ".venv",
    ".security-venv",
    ".runtime-sbom-venv",
    ".hypothesis",
    "__pycache__",
    "site-packages",
    "local-private",
    "security-canary.txt",
}


def validate_path(name: str) -> tuple[str, ...]:
    """Reject unsafe or unwanted archive paths."""
    path = PurePosixPath(name)
    parts = path.parts

    assert not path.is_absolute(), name
    assert ".." not in parts, name
    assert not FORBIDDEN.intersection(parts), name

    return parts


def validate_sdist(path: Path) -> None:
    """Verify source distribution boundaries."""
    with tarfile.open(path) as archive:
        for member in archive.getmembers():
            parts = validate_path(member.name)

            assert member.isfile() or member.isdir(), member.name

            if len(parts) > 1:
                assert parts[1] in ALLOWED_SDIST_ROOTS, member.name

    print(f"PASS: Source distribution security: {path.name}")


def validate_wheel(path: Path) -> None:
    """Verify wheel package boundaries."""
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()

        assert "pironman/py.typed" in names

        for name in names:
            parts = validate_path(name)
            root = parts[0]

            assert root in {"pironman", "conformance"} or root.endswith(".dist-info"), (
                name
            )

    print(f"PASS: Wheel security: {path.name}")


def main() -> None:
    """Validate both distribution formats."""
    root = Path(sys.argv[1])

    sdists = list(root.glob("*.tar.gz"))
    wheels = list(root.glob("*.whl"))

    assert len(sdists) == 1, sdists
    assert len(wheels) == 1, wheels

    validate_sdist(sdists[0])
    validate_wheel(wheels[0])


if __name__ == "__main__":
    main()
