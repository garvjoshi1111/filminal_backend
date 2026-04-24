import json
import os

from openai import OpenAI

_SYSTEM_PROMPT = """You are a film industry analyst. Given production-related text, classify it.

Return ONLY valid JSON with these exact keys:
{
  "stage": "pre-production" | "production" | "post-production" | "unknown",
  "is_pre_production": true | false,
  "confidence_score": 0.0–1.0,
  "signals": ["list", "of", "detected", "phrases"],
  "production_name": "string or null"
}

confidence_score = how confident you are that this is in pre-production specifically.
signals = specific phrases or facts from the text that informed your decision."""


def run(text: str) -> dict:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set")

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        temperature=0.1,
    )

    data = json.loads(response.choices[0].message.content)
    return {
        "stage": data.get("stage", "unknown"),
        "is_pre_production": bool(data.get("is_pre_production", False)),
        "confidence_score": round(float(data.get("confidence_score", 0.5)), 3),
        "signals": data.get("signals", []),
        "method": "openai",
        "production_name": data.get("production_name"),
    }
