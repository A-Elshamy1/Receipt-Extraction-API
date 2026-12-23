"""These tests use a fake Ollama, so they are fast and give the same result."""

import json

import httpx2
import pytest

from receipt_extractor.extraction import ExtractionError, Item, extract_receipt


def fake_ollama(answer: str, status: int = 200) -> httpx2.Client:
    def reply(_: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(status, json={"message": {"content": answer}})

    return httpx2.Client(transport=httpx2.MockTransport(reply))


def test_prices_become_numbers() -> None:
    answer = json.dumps(
        {"items": [{"name": "EGG TART", "price": "13,000"}], "total": "13.000"}
    )
    receipt = extract_receipt("EGG TART 13,000", fake_ollama(answer))
    assert receipt.items == [Item(name="EGG TART", price=13_000)]
    assert receipt.total == 13_000


@pytest.mark.parametrize(
    "answer", ["not json", '{"items": []}', '{"items": [], "total": "abc"}']
)
def test_bad_answer_is_rejected(answer: str) -> None:
    with pytest.raises(ExtractionError, match="Unusable model answer"):
        extract_receipt("TOTAL", fake_ollama(answer))


def test_ollama_failure_is_reported() -> None:
    with pytest.raises(ExtractionError, match="Could not get an answer"):
        extract_receipt("TOTAL", fake_ollama("", status=500))


def test_symbols_added_by_the_model_are_rejected() -> None:
    answer = json.dumps({"items": [], "total": "$45,500"})
    with pytest.raises(ExtractionError, match="Unusable model answer"):
        extract_receipt("TOTAL 45,500", fake_ollama(answer))
