"""Run the web page without a browser."""

import json
from pathlib import Path

import httpx2
import pytest
from streamlit.testing.v1 import AppTest

APP = Path(__file__).parents[1] / "ui" / "app.py"


def press_read(
    monkeypatch: pytest.MonkeyPatch, reply: httpx2.Response | None
) -> AppTest:
    def fake_post(*_: object, **__: object) -> httpx2.Response:
        if reply is None:
            raise httpx2.ConnectError("API is stopped")
        return reply

    monkeypatch.setattr(httpx2, "post", fake_post)
    page = AppTest.from_file(str(APP), default_timeout=20).run()
    page.file_uploader[0].upload("receipt.png", PNG, "image/png").run()
    return page.button[0].click().run()


PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010802000000907753de"
    "0000000c49444154789c63f8ffff3f0005fe02fe0def46b80000000049454e44ae426082"
)


def test_shows_the_total(monkeypatch: pytest.MonkeyPatch) -> None:
    body = {"items": [{"name": "EGG TART", "price": 13_000}], "total": 13_000}
    page = press_read(monkeypatch, httpx2.Response(200, content=json.dumps(body)))
    assert page.metric[0].value == "Rp 13,000"


def test_shows_the_api_error(monkeypatch: pytest.MonkeyPatch) -> None:
    reply = httpx2.Response(422, json={"detail": "No text was found in the image."})
    page = press_read(monkeypatch, reply)
    assert page.error[0].value == "No text was found in the image."


def test_explains_when_the_api_is_stopped(monkeypatch: pytest.MonkeyPatch) -> None:
    page = press_read(monkeypatch, None)
    assert "Can't reach the API" in page.error[0].value
