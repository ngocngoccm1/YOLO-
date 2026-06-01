from pathlib import Path

from app.models.annotation import ProductAnnotation
from app.utils.file_utils import ensure_directory


class YoloLabelRepository:
    """Write YOLO label files for training."""

    def __init__(self, labels_dir: Path) -> None:
        self.labels_dir = labels_dir

    def save(self, annotation: ProductAnnotation) -> Path:
        """Write one YOLO txt file matching the image stem."""
        ensure_directory(self.labels_dir)
        label_path = self.labels_dir / f"{Path(annotation.image_name).stem}.txt"
        label_path.write_text(
            annotation.yolo_bbox.as_line(annotation.class_id) + "\n",
            encoding="utf-8",
        )
        return label_path
