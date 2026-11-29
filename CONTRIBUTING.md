# Contributing

Create a virtual environment and install development dependencies:

    python -m venv .venv
    source .venv/bin/activate
    pip install -e ".[test]"

Run checks before submitting changes:

    ruff check .
    ruff format --check .
    mypy src
    pytest
    python -m build
    twine check dist/*

Do not commit real device identifiers, IP addresses,
credentials or unsanitized hardware API responses.
