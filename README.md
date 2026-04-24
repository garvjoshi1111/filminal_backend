# Filminal — Backend

Classifies film/TV production text and returns whether it's in pre-production, with a confidence score.

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Copy the env file and add your OpenAI key (only needed for ambiguous cases — heuristics handle the rest):

```bash
cp .env.example .env
```

## Run

```bash
uvicorn main:app --reload --port 8000
```

## Endpoint

```
POST /classify
Content-Type: application/json

{ "text": "..." }
```

Accepts plain text, JSON, scraped HTML, or broken JSON — the API figures out the format automatically.

**Response:**

```json
{
  "stage": "pre-production",
  "is_pre_production": true,
  "confidence_score": 0.91,
  "signals": ["casting call", "hiring crew"],
  "method": "heuristic",
  "payload_type": "text",
  "production_name": null
}
```

`method` will be `heuristic` when signals are clear, `openai` when the text is ambiguous and a key is set.

## Project structure

```
core/
  detector.py               # detects payload type, extracts plain text
  classification/
    heuristic.py            # weighted keyword scoring
    openai_fallback.py      # GPT-4o-mini for low-confidence cases
    router.py               # wires detect → extract → classify
main.py                     # FastAPI app
models.py                   # request/response schemas
```
