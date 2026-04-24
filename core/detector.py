import json
import re
from enum import Enum
from html.parser import HTMLParser


class PayloadType(str, Enum):
    JSON = "json"
    HTML = "html"
    BROKEN_JSON = "broken_json"
    TEXT = "text"


# ---------------------------------------------------------------------------
# Detection
# ---------------------------------------------------------------------------

def is_json(text: str) -> bool:
    """Strict check — valid parseable JSON only."""
    try:
        json.loads(text.strip())
        return True
    except (json.JSONDecodeError, ValueError):
        return False


def detect_type(text: str) -> PayloadType:
    stripped = text.strip()
    if is_json(stripped):
        return PayloadType.JSON
    if _looks_like_html(stripped):
        return PayloadType.HTML
    if _looks_like_broken_json(stripped):
        return PayloadType.BROKEN_JSON
    return PayloadType.TEXT


def _looks_like_html(text: str) -> bool:
    return bool(re.search(r"<[a-zA-Z][^>]*>", text))


def _looks_like_broken_json(text: str) -> bool:
    return ("{" in text or "[" in text) and '"' in text


# ---------------------------------------------------------------------------
# Extraction — pull readable text out of each format
# ---------------------------------------------------------------------------

_JSON_TEXT_FIELDS = {
    "title", "description", "content", "body", "text", "summary",
    "headline", "synopsis", "overview", "name", "message", "article", "blurb",
}


def to_plain_text(text: str, payload_type: PayloadType) -> str:
    if payload_type == PayloadType.JSON:
        return _extract_json(text)
    if payload_type == PayloadType.HTML:
        return _extract_html(text)
    if payload_type == PayloadType.BROKEN_JSON:
        return _extract_broken_json(text)
    return text


def _extract_json(text: str) -> str:
    data = json.loads(text.strip())
    parts: list[str] = []

    def _walk(obj: object) -> None:
        if isinstance(obj, dict):
            for key, val in obj.items():
                if key.lower() in _JSON_TEXT_FIELDS and isinstance(val, str):
                    parts.append(val)
                else:
                    _walk(val)
        elif isinstance(obj, list):
            for item in obj:
                _walk(item)

    _walk(data)
    return " ".join(parts) if parts else text


class _StripTags(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._parts: list[str] = []
        self._skip = False

    def handle_starttag(self, tag: str, attrs: object) -> None:
        if tag in ("script", "style"):
            self._skip = True

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style"):
            self._skip = False

    def handle_data(self, data: str) -> None:
        if not self._skip and data.strip():
            self._parts.append(data.strip())

    def result(self) -> str:
        return " ".join(self._parts)


def _extract_html(text: str) -> str:
    parser = _StripTags()
    parser.feed(text)
    return parser.result()


def _extract_broken_json(text: str) -> str:
    # Quoted string values first
    values = re.findall(r'"([^"]{8,})"', text)
    # Then strip JSON syntax chars to recover unquoted text
    bare = re.sub(r'[{}\[\]":]', " ", text)
    bare = re.sub(r"\s+", " ", bare).strip()
    return (" ".join(values) + " " + bare).strip()
