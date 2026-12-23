from io import BytesIO

from PIL import Image, ImageDraw, ImageFont

from receipt_extractor.ocr import Piece, join_rows, read_text


def make_image(text: str, tilt: float = 0) -> bytes:
    image = Image.new("RGB", (900, 400), "white")
    ImageDraw.Draw(image).multiline_text(
        (60, 80), text, fill="black", font=ImageFont.load_default(size=40)
    )
    buffer = BytesIO()
    image.rotate(tilt, fillcolor="white").save(buffer, format="PNG")
    return buffer.getvalue()


def test_name_and_price_on_same_row_are_joined() -> None:
    pieces = [
        Piece("16,500", left=575, middle=566, height=43),
        Piece("REAL GANACHE", left=175, middle=569, height=37),
        Piece("EGG TART", left=199, middle=603, height=39),
        Piece("13,000", left=575, middle=600, height=40),
    ]
    assert join_rows(pieces) == "REAL GANACHE  16,500\nEGG TART  13,000"


def test_rows_stay_separate_on_a_tilted_photo() -> None:
    gap = " " * 40
    photo = make_image(f"TOTAL{gap}20,000\nCASH{gap}50,000", tilt=5)
    assert read_text(photo) == "TOTAL  20,000\nCASH  50,000"


def test_reads_text_from_an_image() -> None:
    assert "45,500" in read_text(make_image("TOTAL 45,500"))


def test_blank_image_gives_empty_text() -> None:
    assert read_text(make_image("")) == ""
