import pytest
from pydantic import ValidationError

from receipt_extractor.config import Settings


def test_defaults_work_without_env_file() -> None:
    assert Settings().environment == "local"


def test_environment_variable_overrides_default(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("RECEIPT_OLLAMA_MODEL", "another-model")
    assert Settings().ollama_model == "another-model"


def test_invalid_value_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RECEIPT_LOG_LEVEL", "LOUD")
    with pytest.raises(ValidationError):
        Settings()
