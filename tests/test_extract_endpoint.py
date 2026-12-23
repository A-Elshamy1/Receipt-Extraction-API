"""Test the endpoint's own decisions. OCR and the LLM are replaced with fakes."""

import httpx2
import pytest
from fastapi.testclient import TestClient

from receipt_extractor import main
from receipt_extractor.extraction import ExtractionError, Item, Receipt


def send(content: bytes) -> httpx2.Response:
    return TestClient(main.app).post("/receipts/extract", files={"image": content})


def test_returns_items_and_total(monkeypatch: pytest.MonkeyPatch) -> None:
    receipt = Receipt(items=[Item(name="EGG TART", price=13_000)], total=13_000)
    monkeypatch.setattr(main, "read_text", lambda _: "TOTAL 13,000")
    monkeypatch.setattr(main, "extract_receipt", lambda _: receipt)

    response = send(b"photo")

    assert response.status_code == 200
    assert response.json() == {
        "items": [{"name": "EGG TART", "price": 13_000}],
        "currency": "IDR",
        "total": 13_000,
    }


def test_file_that_is_not_an_image() -> None:
    assert send(b"hello").status_code == 400


def test_image_that_is_too_large(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main, "MAX_IMAGE_BYTES", 3)
    assert send(b"1234").status_code == 413


def test_image_without_text(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(main, "read_text", lambda _: "")
    assert send(b"photo").status_code == 422


def test_model_failure_hides_internal_details(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(_: str) -> Receipt:
        raise ExtractionError("internal details")

    monkeypatch.setattr(main, "read_text", lambda _: "TOTAL")
    monkeypatch.setattr(main, "extract_receipt", fail)

    response = send(b"photo")

    assert response.status_code == 502
    assert "internal details" not in response.text
