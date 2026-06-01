from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from app.models.bbox import BoundingBox, YoloBoundingBox


@dataclass(frozen=True)
class ProductAnnotation:
    """Annotation data for one packaging image."""

    image_name: str
    source_image_path: Path
    dataset_image_path: Path
    product_name: str
    weight: str
    class_id: int
    bbox: BoundingBox
    yolo_bbox: YoloBoundingBox
    annotated_at: str
    status: str = "annotated"

    @classmethod
    def create(
        cls,
        image_name: str,
        source_image_path: Path,
        dataset_image_path: Path,
        product_name: str,
        weight: str,
        class_id: int,
        bbox: BoundingBox,
        image_width: int,
        image_height: int,
    ) -> "ProductAnnotation":
        """Create an annotation and compute its YOLO coordinates."""
        return cls(
            image_name=image_name,
            source_image_path=source_image_path,
            dataset_image_path=dataset_image_path,
            product_name=product_name.strip(),
            weight=weight.strip(),
            class_id=class_id,
            bbox=bbox,
            yolo_bbox=bbox.normalized(image_width, image_height),
            annotated_at=datetime.now(timezone.utc).isoformat(),
        )

    def to_csv_row(self) -> dict[str, object]:
        """Serialize annotation for products.csv."""
        return {
            "image_name": self.image_name,
            "source_image_path": str(self.source_image_path),
            "dataset_image_path": str(self.dataset_image_path),
            "product_name": self.product_name,
            "weight": self.weight,
            "class_id": self.class_id,
            "x1": self.bbox.x1,
            "y1": self.bbox.y1,
            "x2": self.bbox.x2,
            "y2": self.bbox.y2,
            "yolo_x_center": self.yolo_bbox.x_center,
            "yolo_y_center": self.yolo_bbox.y_center,
            "yolo_width": self.yolo_bbox.width,
            "yolo_height": self.yolo_bbox.height,
            "annotated_at": self.annotated_at,
            "status": self.status,
        }

    def to_json_dict(self) -> dict[str, object]:
        """Serialize annotation for annotations.jsonl."""
        return {
            "image_name": self.image_name,
            "product_name": self.product_name,
            "weight": self.weight,
            "bbox": {
                "x1": self.bbox.x1,
                "y1": self.bbox.y1,
                "x2": self.bbox.x2,
                "y2": self.bbox.y2,
            },
            "yolo_bbox": {
                "x_center": self.yolo_bbox.x_center,
                "y_center": self.yolo_bbox.y_center,
                "width": self.yolo_bbox.width,
                "height": self.yolo_bbox.height,
            },
            "class_id": self.class_id,
            "status": self.status,
        }
