import json
import os

import pytest

pytest_plugins = ["tests.conftest"]


@pytest.fixture
def measure():
    """Record a measured value so tools/verify.py can print it."""

    def write(name, value):
        path = os.environ.get("MEASUREMENTS")
        if path:
            with open(path, "a") as file:
                file.write(json.dumps({name: value}) + "\n")
        return value

    return write
