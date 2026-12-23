import os
from collections.abc import Iterator
from pathlib import Path

import pytest

from receipt_extractor.config import get_settings


@pytest.fixture(autouse=True)
def isolated_settings(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> Iterator[None]:
    """Keep the developer's own .env and variables out of the tests."""
    for name in list(os.environ):
        if name.upper().startswith("RECEIPT_"):
            monkeypatch.delenv(name)
    monkeypatch.chdir(tmp_path)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
