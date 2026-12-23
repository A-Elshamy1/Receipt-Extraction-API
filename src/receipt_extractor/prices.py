"""Turn prices written on Indonesian receipts into numbers."""

import re

PRICE_PATTERN = re.compile(
    r"(?P<sign>-?)"
    r"(?:Rp\.?)?\s*"  # optional currency: "Rp" or "Rp."
    r"(?P<number>[0-9]{1,3}(?:[., ][0-9]{3})+|[0-9]+)"  # "16,500" or "30000"
    r"(?:[.,]00)?",  # optional empty decimals: ".00"
    re.IGNORECASE,
)


def parse_price(text: str) -> int:
    """Convert text such as "16,500" or "Rp 23.000" to whole rupiah.

    Raises ValueError when the text is not a price we recognise. A clear error
    is safer than a wrong number.
    """
    match = PRICE_PATTERN.fullmatch(text.strip())
    if match is None:
        raise ValueError(f"Not a recognised price: {text!r}")

    digits = re.sub(r"[., ]", "", match["number"])
    return int(match["sign"] + digits)
