import json
from pathlib import Path

from app.models.annotation import ProductAnnotation
from app.utils.file_utils import ensure_directory


class JsonlAnnotationRepository:
    """Append detailed annotation events to JSONL."""

    def __init__(self, jsonl_path: Path) -> None:
        self.jsonl_path = jsonl_path

    def append(self, annotation: ProductAnnotation) -> None:
        """Append one annotation record."""
        ensure_directory(self.jsonl_path.parent)
        with self.jsonl_path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(annotation.to_json_dict(), ensure_ascii=False) + "\n")
