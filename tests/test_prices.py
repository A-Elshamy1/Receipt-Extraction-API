import pytest

from receipt_extractor.prices import parse_price


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("16,500", 16_500),
        ("23.000", 23_000),
        ("2,352,460", 2_352_460),
        ("18 000", 18_000),
        ("30000", 30_000),
        ("0", 0),
        ("Rp. 35.000", 35_000),
        ("Rp 58000.00", 58_000),
        ("-Rp 34,363", -34_363),
    ],
)
def test_formats_found_on_real_receipts(text: str, expected: int) -> None:
    assert parse_price(text) == expected


@pytest.mark.parametrize("text", ["", "abc", "TOTAL 500", "16,50", "1,2,3"])
def test_unclear_text_is_rejected(text: str) -> None:
    with pytest.raises(ValueError, match="Not a recognised price"):
        parse_price(text)
