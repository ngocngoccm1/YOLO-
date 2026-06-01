from pathlib import Path

import pandas as pd

from app.models.annotation import ProductAnnotation
from app.utils.file_utils import ensure_directory


class CsvAnnotationRepository:
    """Store latest annotation metadata in a CSV file."""

    COLUMNS = [
        "image_name",
        "source_image_path",
        "dataset_image_path",
        "product_name",
        "weight",
        "class_id",
        "x1",
        "y1",
        "x2",
        "y2",
        "yolo_x_center",
        "yolo_y_center",
        "yolo_width",
        "yolo_height",
        "annotated_at",
        "status",
    ]

    def __init__(self, csv_path: Path) -> None:
        self.csv_path = csv_path

    def save(self, annotation: ProductAnnotation) -> None:
        """Insert or replace one image annotation."""
        ensure_directory(self.csv_path.parent)
        row = annotation.to_csv_row()
        dataframe = self._read_dataframe()
        if dataframe.empty:
            dataframe = pd.DataFrame([row], columns=self.COLUMNS)
        else:
            dataframe = dataframe[dataframe["image_name"] != annotation.image_name]
            dataframe = pd.concat(
                [dataframe, pd.DataFrame([row], columns=self.COLUMNS)],
                ignore_index=True,
            )
        dataframe.to_csv(self.csv_path, index=False, encoding="utf-8")

    def find_by_image_name(self, image_name: str) -> ProductAnnotation | None:
        """Load a previously saved annotation by image name."""
        dataframe = self._read_dataframe()
        if dataframe.empty:
            return None

        matches = dataframe[dataframe["image_name"] == image_name]
        if matches.empty:
            return None

        from app.models.bbox import BoundingBox, YoloBoundingBox

        row = matches.iloc[-1]
        return ProductAnnotation(
            image_name=str(row["image_name"]),
            source_image_path=Path(str(row["source_image_path"])),
            dataset_image_path=Path(str(row["dataset_image_path"])),
            product_name=str(row["product_name"]),
            weight="" if pd.isna(row["weight"]) else str(row["weight"]),
            class_id=int(row["class_id"]),
            bbox=BoundingBox(
                x1=float(row["x1"]),
                y1=float(row["y1"]),
                x2=float(row["x2"]),
                y2=float(row["y2"]),
            ),
            yolo_bbox=YoloBoundingBox(
                x_center=float(row["yolo_x_center"]),
                y_center=float(row["yolo_y_center"]),
                width=float(row["yolo_width"]),
                height=float(row["yolo_height"]),
            ),
            annotated_at=str(row["annotated_at"]),
            status=str(row["status"]),
        )

    def _read_dataframe(self) -> pd.DataFrame:
        if not self.csv_path.exists():
            return pd.DataFrame(columns=self.COLUMNS)
        return pd.read_csv(self.csv_path)
