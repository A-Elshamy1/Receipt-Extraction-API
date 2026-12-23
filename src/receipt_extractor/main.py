"""The web API."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel

from receipt_extractor.config import get_settings
from receipt_extractor.extraction import ExtractionError, Receipt, extract_receipt
from receipt_extractor.ocr import InvalidImageError, read_text

logger = logging.getLogger(__name__)

MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB


class HealthResponse(BaseModel):
    status: str
    environment: str


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Run once at startup, before the first request."""
    settings = get_settings()
    logging.basicConfig(
        level=settings.log_level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    logger.info(
        "Starting: environment=%s model=%s",
        settings.environment,
        settings.ollama_model,
    )
    yield


app = FastAPI(title="Receipt Extraction API", version="0.1.0", lifespan=lifespan)


@app.get("/health")
def health() -> HealthResponse:
    """Tell a monitoring system that the app is running."""
    return HealthResponse(status="ok", environment=get_settings().environment)


@app.post("/receipts/extract")
def extract(image: UploadFile) -> Receipt:
    """Read a receipt photo and return its items and total."""
    data = image.file.read(MAX_IMAGE_BYTES + 1)
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "The image is larger than 10 MB.")

    try:
        text = read_text(data)
    except InvalidImageError as error:
        raise HTTPException(400, "The file is not a readable image.") from error
    if not text:
        raise HTTPException(422, "No text was found in the image.")

    try:
        return extract_receipt(text)
    except ExtractionError as error:
        logger.warning("Extraction failed: %s", error)
        raise HTTPException(502, "The model could not read this receipt.") from error
