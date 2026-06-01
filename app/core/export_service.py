from pathlib import Path

import yaml

from app.models.config import AppConfig
from app.utils.file_utils import ensure_directory


class ExportService:
    """Export YOLO dataset config files."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def export_data_yaml(self) -> Path:
        """Write dataset/data.yaml for YOLO training."""
        output_path = self.config.paths.data_yaml
        ensure_directory(output_path.parent)
        payload = {
            "path": str(self.config.project_root / "dataset"),
            "train": "images/train",
            "val": "images/train",
            "names": {self.config.dataset.class_id: self.config.dataset.class_name},
        }
        with output_path.open("w", encoding="utf-8") as file:
            yaml.safe_dump(payload, file, sort_keys=False, allow_unicode=True)
        return output_path
