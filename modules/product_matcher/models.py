from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any


class MatchStatus(str, Enum):
    """Product matching result status."""

    MATCH = "MATCH"
    POSSIBLE_MATCH = "POSSIBLE_MATCH"
    NOT_FOUND = "NOT_FOUND"
    ERROR = "ERROR"


@dataclass(frozen=True)
class ProductRecord:
    """One standard product row loaded from the Excel catalog."""

    product_vi: str
    product_en: str
    weight: str
    sheet_name: str
    row_number: int
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ImageProductCandidate:
    """Product information extracted from an image name and optional OCR text."""

    image_path: Path
    file_name: str
    product_name_detected: str
    weight_detected: str
    source_text: str


@dataclass(frozen=True)
class MatchResult:
    """Final matching result for one image."""

    file_name: str
    image_path: str
    product_name_detected: str
    weight_detected: str
    matched_product_vi: str
    matched_product_en: str
    matched_weight: str
    match_score: float
    status: MatchStatus
    reason: str
    processed_time: str

    def to_dict(self) -> dict[str, object]:
        """Convert result to a table/export row."""
        return {
            "file_name": self.file_name,
            "image_path": self.image_path,
            "product_name_detected": self.product_name_detected,
            "weight_detected": self.weight_detected,
            "matched_product_vi": self.matched_product_vi,
            "matched_product_en": self.matched_product_en,
            "matched_weight": self.matched_weight,
            "match_score": round(self.match_score, 2),
            "status": self.status.value,
            "reason": self.reason,
            "processed_time": self.processed_time,
        }
