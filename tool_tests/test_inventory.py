"""Verify endpoint inventory consistency."""

import ast
import inspect
from pathlib import Path

from conformance.inventory import ENDPOINTS, render_inventory
from pironman import PironmanClient


def test_inventory_counts() -> None:
    assert len(ENDPOINTS) == 15
    assert sum(item.method == "GET" for item in ENDPOINTS) == 4
    assert sum(item.method == "POST" for item in ENDPOINTS) == 11
    assert len({item.path for item in ENDPOINTS}) == 15


def test_inventory_sdk_methods_exist() -> None:
    for item in ENDPOINTS:
        assert inspect.iscoroutinefunction(getattr(PironmanClient, item.sdk_method))


def test_inventory_matches_client_routes() -> None:
    tree = ast.parse(inspect.getsource(PironmanClient))

    routes: set[tuple[str, str]] = set()

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue

        if not isinstance(node.func, ast.Attribute):
            continue

        if not node.args:
            continue

        arg = node.args[0]

        if not isinstance(arg, ast.Constant):
            continue

        if not isinstance(arg.value, str):
            continue

        if node.func.attr in {"_async_get", "_async_get_object"}:
            routes.add(("GET", arg.value))

        if node.func.attr == "async_post":
            routes.add(("POST", arg.value))

    assert routes == {(item.method, item.path) for item in ENDPOINTS}


def test_live_test_mapping() -> None:
    path = Path(__file__).resolve().parents[1] / "conformance" / "test_live_api.py"

    tree = ast.parse(path.read_text())
    tests = {
        node.name
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef) and node.name.startswith("test_")
    }

    mapped = {name for item in ENDPOINTS for name in item.live_tests}

    assert mapped == tests

    for item in ENDPOINTS:
        if item.method == "POST":
            assert not item.live_tests


def test_inventory_documentation() -> None:
    text = render_inventory()
    assert "not all vendor routes" in text
    assert "get-device-info" in text
    assert "set-oled-sleep-timeout" in text
    assert "not proof of execution" in text

    path = Path(__file__).resolve().parents[1] / "conformance" / "ENDPOINTS.md"
    assert path.read_text() == text
