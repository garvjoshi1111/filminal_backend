from core.detector import detect_type, to_plain_text
from core.classification import heuristic, openai_fallback


def classify(raw: str) -> dict:
    payload_type = detect_type(raw)
    text = to_plain_text(raw, payload_type)

    result = heuristic.run(text)

    if result["method"] == "uncertain":
        try:
            result = openai_fallback.run(text)
        except Exception:
            result["method"] = "heuristic"

    result["payload_type"] = payload_type.value
    return result
