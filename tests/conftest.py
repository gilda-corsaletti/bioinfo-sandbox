from pathlib import Path

import pytest


@pytest.fixture
def load_dataset():
    """Returns a function that allows you to read any file in data/datasets/."""

    def _loader(filename: str) -> str:
        filepath = Path(__file__).parent.parent / "data" / "datasets" / filename
        return filepath.read_text(encoding="utf-8").strip()

    return _loader
