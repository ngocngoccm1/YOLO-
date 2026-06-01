from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher

try:
    from rapidfuzz import fuzz
except ImportError:  # pragma: no cover - fallback for minimal environments
    fuzz = None


_WEIGHT_PATTERN = re.compile(
    r"(?P<value>\d+(?:[.,]\d+)?)\s*(?P<unit>kg|g|gr|gram|grams|ml|l|lit|liter|litre)\b",
    re.IGNORECASE,
)


def normalize_text(value: object) -> str:
    """Normalize text for accent-insensitive fuzzy matching."""
    if value is None:
        return ""
    text = str(value).strip().lower()
    text = "".join(
        char
        for char in unicodedata.normalize("NFD", text)
        if unicodedata.category(char) != "Mn"
    )
    text = text.replace("đ", "d")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_weight(text: str) -> str:
    """Extract the first product weight found in text."""
    match = _WEIGHT_PATTERN.search(text or "")
    if not match:
        return ""

    value = match.group("value").replace(",", ".")
    unit = match.group("unit").lower()
    number = float(value)
    if unit in {"kg"}:
        number *= 1000
        unit = "g"
    elif unit in {"gr", "gram", "grams"}:
        unit = "g"
    elif unit in {"l", "lit", "liter", "litre"}:
        number *= 1000
        unit = "ml"

    if number.is_integer():
        return f"{int(number)}{unit}"
    return f"{number:g}{unit}"


def normalize_weight(value: object) -> str:
    """Normalize numeric or text weights into a comparable string."""
    if value is None:
        return ""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if float(value).is_integer():
            return f"{int(value)}g"
        return f"{float(value):g}g"

    text = str(value).strip()
    if not text:
        return ""
    extracted = extract_weight(text)
    if extracted:
        return extracted
    if re.fullmatch(r"\d+(?:[.,]\d+)?", text):
        number = float(text.replace(",", "."))
        return f"{int(number)}g" if number.is_integer() else f"{number:g}g"
    return normalize_text(text)


def strip_weight(text: str) -> str:
    """Remove weight tokens from text."""
    return _WEIGHT_PATTERN.sub(" ", text or "")


def fuzzy_score(left: str, right: str) -> float:
    """Return a 0-100 fuzzy score using rapidfuzz when available."""
    left_norm = normalize_text(left)
    right_norm = normalize_text(right)
    if not left_norm or not right_norm:
        return 0.0
    if fuzz:
        return float(fuzz.WRatio(left_norm, right_norm))
    return SequenceMatcher(None, left_norm, right_norm).ratio() * 100


def cleanup_candidate_name(text: str) -> str:
    """Clean file/OCR text into a product-name candidate."""
    cleaned = strip_weight(text)
    cleaned = re.sub(r"\btk\s*\d+\b", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b\d{2,8}\b", " ", cleaned)
    cleaned = re.sub(r"[_\-()]+", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned
