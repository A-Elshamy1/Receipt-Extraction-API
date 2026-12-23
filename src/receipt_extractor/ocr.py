"""Read the text on a receipt photo."""

from dataclasses import dataclass
from functools import lru_cache
from io import BytesIO
from threading import Lock

import numpy as np
from PIL import Image
from rapidocr import RapidOCR
from rapidocr.utils.output import RapidOCROutput

# The API can handle several requests at once, but OCR runs one photo at a time.
OCR_LOCK = Lock()


class InvalidImageError(Exception):
    """The file is not an image we can open."""


@dataclass
class Piece:
    """One piece of text and where it sits on the photo, in pixels."""

    text: str
    left: float
    middle: float  # vertical centre, after correcting for a tilted photo
    height: float


@lru_cache
def get_engine() -> RapidOCR:
    """Load the OCR models once, because loading them is slow."""
    return RapidOCR(params={"Global.log_level": "warning"})


def read_text(image: bytes) -> str:
    """Return the text on the photo, one receipt row per line."""
    try:
        Image.open(BytesIO(image)).load()
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        raise InvalidImageError(str(error)) from error

    with OCR_LOCK:
        result = get_engine()(image)
    if not isinstance(result, RapidOCROutput):
        raise TypeError(f"Unexpected OCR result: {type(result).__name__}")
    if result.boxes is None or result.txts is None:
        return ""  # no text found

    # Each box is four corners: top-left, top-right, bottom-right, bottom-left.
    corners = result.boxes
    widths = corners[:, 1, 0] - corners[:, 0, 0]
    rises = corners[:, 1, 1] - corners[:, 0, 1]
    tilt = float(np.median(rises / np.maximum(widths, 1)))
    centres = corners.mean(axis=1)

    pieces = [
        Piece(
            text=text,
            left=float(box[0, 0]),
            middle=float(centre[1] - tilt * centre[0]),
            height=float(np.linalg.norm(box[3] - box[0])),
        )
        for box, centre, text in zip(corners, centres, result.txts, strict=True)
    ]
    return join_rows(pieces)


def join_rows(pieces: list[Piece]) -> str:
    """Put pieces at the same height on one line, ordered left to right."""
    rows: list[list[Piece]] = []
    for piece in sorted(pieces, key=lambda p: p.middle):
        if rows:
            first = rows[-1][0]
            distance = piece.middle - first.middle
            if distance < min(piece.height, first.height) / 2:
                rows[-1].append(piece)
                continue
        rows.append([piece])

    return "\n".join(
        "  ".join(piece.text for piece in sorted(row, key=lambda p: p.left))
        for row in rows
    )
