"""Compare our answers with the correct answers for CORD receipts.

Usage: uv run python scripts/evaluate.py FIRST COUNT [validation|test]
Example: uv run python scripts/evaluate.py 0 25

Use validation while improving the project. Test is for the final result only.
"""

import json
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq

from receipt_extractor.config import get_settings
from receipt_extractor.extraction import ExtractionError, extract_receipt
from receipt_extractor.ocr import read_text
from receipt_extractor.prices import parse_price

CORD_DIR = Path("data/cord")
CACHE_DIR = Path("data/ocr_cache")  # delete this folder after changing the OCR code


def cached_text(split: str, number: int, image: bytes) -> str:
    """Run OCR once per receipt, so testing the model again is quick."""
    file = CACHE_DIR / split / f"{number}.txt"
    if not file.exists():
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(read_text(image), encoding="utf-8")
    return file.read_text(encoding="utf-8")


def correct_answers(row: dict[str, Any]) -> tuple[int | None, list[int]]:
    """Return the correct total and item prices."""
    answers = json.loads(row["ground_truth"])["gt_parse"]
    menu = answers.get("menu", [])
    items = menu if isinstance(menu, list) else [menu]
    total = answers["total"].get("total_price")
    # One receipt's correct answers mark prices with a star, such as "*46000".
    prices = [
        parse_price(item["price"].lstrip("*")) for item in items if item.get("price")
    ]
    return (parse_price(total) if total else None), prices


def main() -> None:
    first, count = int(sys.argv[1]), int(sys.argv[2])
    split = sys.argv[3] if len(sys.argv) > 3 else "validation"
    if split not in ("validation", "test"):
        sys.exit("The third argument must be validation or test")
    table = pq.read_table(next(CORD_DIR.glob(f"{split}-*.parquet")))

    totals = right_totals = failed = 0
    expected = returned = matched = 0
    seconds = 0.0

    for offset, row in enumerate(table.slice(first, count).to_pylist()):
        number = first + offset
        text = cached_text(split, number, row["image"]["bytes"])
        total, prices = correct_answers(row)
        totals += total is not None
        expected += len(prices)

        start = time.perf_counter()
        try:
            receipt = extract_receipt(text)
        except ExtractionError as error:
            failed += 1
            print(f"{number}: failed: {str(error)[:80]!r}")
            continue
        finally:
            seconds += time.perf_counter() - start

        found = [item.price for item in receipt.items]
        returned += len(found)
        matched += (Counter(found) & Counter(prices)).total()
        if total is not None:
            right_totals += receipt.total == total
            if receipt.total != total:
                print(f"{number}: total {receipt.total}, correct {total}")

    print(
        f"\nModel: {get_settings().ollama_model}, {split} receipts: {first} to {number}"
    )
    print(f"Totals right:       {right_totals}/{totals}")
    print(f"Item prices found:  {matched}/{expected}")
    print(f"Item prices wrong or extra: {returned - matched}/{returned}")
    print(f"Failed receipts:    {failed}")
    print(f"Seconds per receipt: {seconds / max(count, 1):.1f}")


if __name__ == "__main__":
    main()
