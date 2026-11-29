"""Basic package import tests."""

import pironman


def test_package_import() -> None:
    """Verify that the package can be imported."""
    assert pironman.__name__ == "pironman"
