"""Print the text OCR finds on a photo.

Usage: uv run python scripts/read_receipt.py data/samples/receipt_0.png
"""

import sys
from pathlib import Path

from receipt_extractor.ocr import read_text


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: read_receipt.py IMAGE")
    print(read_text(Path(sys.argv[1]).read_bytes()))


if __name__ == "__main__":
    main()
