"""Ask a local LLM to find the items and total in receipt text."""

from typing import Annotated

import httpx2
from pydantic import BaseModel, Field

from receipt_extractor.config import get_settings
from receipt_extractor.prices import parse_price

INSTRUCTIONS = """You extract data from the text of a shop receipt.

items: every purchased product, with its name and the price at the end of its line.
Subtotal, tax, discount, total, cash and change are not products.

total: the final amount to pay, after tax and discount. It is usually on the line
named TOTAL or GRAND TOTAL. It is never the cash paid or the change returned.

Copy names and prices exactly as written. Never invent or calculate values."""

# A made-up receipt with its answer, to show the model what we want.
EXAMPLE_TEXT = """2 x  @15.000
NASI GORENG  30.000
1 ES TEH  5,000
SUBTOTAL  35.000
TAX 10%  3.500
TOTAL  38.500
CASH  50.000
CHANGE  11.500"""

EXAMPLE_ANSWER = """{"items": [{"name": "NASI GORENG", "price": "30.000"}, \
{"name": "ES TEH", "price": "5,000"}], "total": "38.500"}"""


# Digits and separators only, so the model cannot add symbols such as "$".
PriceText = Annotated[str, Field(pattern=r"^-?[0-9][0-9.,]*$")]


class ModelItem(BaseModel):
    """An item as the model writes it: the price is still text."""

    name: str
    price: PriceText


class ModelReceipt(BaseModel):
    items: list[ModelItem]
    total: PriceText


class Item(BaseModel):
    """An item as we return it: the price is a checked number."""

    name: str
    price: int


class Receipt(BaseModel):
    items: list[Item]
    currency: str = "IDR"
    total: int


class ExtractionError(Exception):
    """The model could not be reached, or its answer was not usable."""


def extract_receipt(text: str, client: httpx2.Client | None = None) -> Receipt:
    """Turn receipt text into a Receipt, or raise ExtractionError."""
    answer = ask_model(text, client or httpx2.Client(timeout=60))
    try:
        raw = ModelReceipt.model_validate_json(answer)
        return Receipt(
            items=[Item(name=i.name, price=parse_price(i.price)) for i in raw.items],
            total=parse_price(raw.total),
        )
    except ValueError as error:
        raise ExtractionError(f"Unusable model answer: {error}") from error


def ask_model(text: str, client: httpx2.Client) -> str:
    """Send the text to Ollama and return the model's JSON answer."""
    settings = get_settings()
    request = {
        "model": settings.ollama_model,
        "messages": [
            {"role": "system", "content": INSTRUCTIONS},
            {"role": "user", "content": EXAMPLE_TEXT},
            {"role": "assistant", "content": EXAMPLE_ANSWER},
            {"role": "user", "content": text},
        ],
        "format": ModelReceipt.model_json_schema(),  # force this JSON shape
        "stream": False,
        "options": {
            "temperature": 0,  # least random answers
            "num_predict": 1000,  # stop runaway answers
        },
    }
    try:
        with client:
            response = client.post(f"{settings.ollama_base_url}api/chat", json=request)
            response.raise_for_status()
            return str(response.json()["message"]["content"])
    except (httpx2.HTTPError, ValueError, KeyError) as error:
        raise ExtractionError(
            f"Could not get an answer from Ollama: {error}"
        ) from error
