# Receipt Extraction API

Turns a photo of a receipt into validated JSON.

![The demo page showing a receipt photo beside its extracted items and total](docs/images/demo.png)

*Receipt photo from [CORD](https://github.com/clovaai/cord), CC BY 4.0.*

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

## What improved accuracy

Each change was measured on the same 25 validation receipts before the next one.

| Change | Correct totals |
|---|---|
| Llama 3.2 1B | 14 of 25 |
| Llama 3.2 3B | 18 of 25 |
| + Keep rows separate on tilted photos | 19 of 25 |
| + Clearer instructions and one worked example | 23 of 25 |

A larger model was only part of the gain. Cleaner input and clearer instructions
added as much again.

## Where it still fails

12 of the 95 test totals were wrong or rejected:

- **6 started in OCR.** For example, `281,435` was read as `2835`.
- **6 came after OCR.** The right number was in the text, but the LLM returned
  something else.

Pydantic checks that a value has the right type, not that it is true, so a wrong
but valid number can still get through.

**Next steps:** try image preprocessing such as contrast adjustment, check that
the returned total appears in the OCR text, and improve item prices.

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
