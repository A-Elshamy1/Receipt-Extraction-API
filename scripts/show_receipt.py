"""Save one CORD receipt as an image plus its correct answers.

Usage: uv run python scripts/show_receipt.py 0
"""

import json
import sys
from pathlib import Path

import pyarrow.parquet as pq

CORD_DIR = Path("data/cord")
OUTPUT_DIR = Path("data/samples")


def main() -> None:
    number = int(sys.argv[1]) if len(sys.argv) > 1 else 0

    # The file is a table: one row per receipt.
    file = next(CORD_DIR.glob("validation-*.parquet"))
    table = pq.read_table(file)
    if not 0 <= number < table.num_rows:
        sys.exit(f"Choose a number from 0 to {table.num_rows - 1}")
    row = table.slice(number, 1).to_pylist()[0]

    # Each row holds the photo and the answers written by people.
    answers = json.loads(row["ground_truth"])["gt_parse"]

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    image_path = OUTPUT_DIR / f"receipt_{number}.png"
    image_path.write_bytes(row["image"]["bytes"])

    print(f"Receipts in file: {table.num_rows}")
    print(f"Image saved to: {image_path}")
    print(json.dumps(answers, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
