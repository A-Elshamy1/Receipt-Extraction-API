"""Run the full flow on one photo: OCR, then the LLM.

Usage: uv run python scripts/extract_receipt.py data/samples/receipt_0.png
"""

import sys
from pathlib import Path

from receipt_extractor.extraction import ExtractionError, extract_receipt
from receipt_extractor.ocr import read_text


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: extract_receipt.py IMAGE")
    text = read_text(Path(sys.argv[1]).read_bytes())
    print(f"--- OCR text\n{text}\n\n--- Result")
    try:
        print(extract_receipt(text).model_dump_json(indent=2))
    except ExtractionError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
