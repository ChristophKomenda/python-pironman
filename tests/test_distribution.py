"""Tests for installed distribution metadata."""

from importlib.metadata import metadata, version

from pironman import PironmanClient, PironmanDeviceInfo


def test_distribution_metadata():
    """Verify installed package metadata."""
    assert version("python-pironman")
    assert metadata("python-pironman")["Name"] == "python-pironman"


def test_public_api():
    """Verify public classes remain importable."""
    assert PironmanClient.__name__ == "PironmanClient"
    assert PironmanDeviceInfo.__name__ == "PironmanDeviceInfo"
