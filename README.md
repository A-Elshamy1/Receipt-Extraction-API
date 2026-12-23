# Receipt Extraction API

Turns a photo of a receipt into validated JSON.

Receipt photo → OCR (RapidOCR) → local LLM (Llama 3.2 3B) → validated JSON

```json
{
  "items": [{"name": "EGG TART", "price": 13000}],
  "total": 13000
}
```

See [docs/spec.md](docs/spec.md) for scope and success criteria.

## Results

Measured on 75 CORD validation receipts that were not used while tuning.

| Measure | Result |
|---|---|
| Correct total | 68 of 73 (93%) |
| Item prices found | 141 of 171 (82%) |
| Item prices wrong or extra | 40 of 181 returned |
| Receipts that failed with an error | 3 of 75 |

The other 25 validation receipts were used for tuning. The CORD test split has
not been used yet.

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
