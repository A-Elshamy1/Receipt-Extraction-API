# Receipt Extraction API

Turns a photo of a receipt into validated JSON.

Receipt photo → OCR (RapidOCR) → local LLM (Llama 3.2 3B) → validated JSON

```json
{
  "items": [{"name": "EGG TART", "price": 13000}],
  "currency": "IDR",
  "total": 13000
}
```

See [docs/spec.md](docs/spec.md) for scope and success criteria.

## Results

Measured once on the 100 CORD test receipts, after all tuning was finished.

| Measure | Test (final) | Validation |
|---|---|---|
| Correct total | 83 of 95 (87%) | 68 of 73 (93%) |
| Item prices found | 182 of 246 (74%) | 141 of 171 (82%) |
| Item prices wrong or extra | 36 of 218 returned | 40 of 181 returned |
| Receipts that failed with an error | 2 of 100 | 3 of 75 |

Validation numbers use the 75 receipts that were not used for tuning. Receipts
without a labelled total are left out of the total score.

**Known limits:** Indonesian rupiah receipts only, item quantities are not
returned, and item names have not been scored.

## Run it

Requires [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com/).

```shell
ollama pull llama3.2:3b
uv sync
cp .env.example .env
uv run uvicorn receipt_extractor.main:app --reload
```

Open http://localhost:8000/docs, choose `POST /receipts/extract`, and upload a photo.

### Web page

Keep the API running, then in a second terminal:

```shell
uv run --group ui streamlit run ui/app.py
```

The page only calls the API. It is a demo, not part of the service.

## Check it

```shell
uv sync --all-groups
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

## Data

Evaluation uses [CORD](https://github.com/clovaai/cord) (CC BY 4.0).
Datasets are not stored in this repository.
