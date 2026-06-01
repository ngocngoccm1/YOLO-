from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BoundingBox:
    """Pixel-space bounding box for a product-name region."""

    x1: float
    y1: float
    x2: float
    y2: float

    @property
    def width(self) -> float:
        return self.x2 - self.x1

    @property
    def height(self) -> float:
        return self.y2 - self.y1

    def normalized(self, image_width: int, image_height: int) -> YoloBoundingBox:
        """Convert pixel coordinates to normalized YOLO coordinates."""
        return YoloBoundingBox(
            x_center=((self.x1 + self.x2) / 2) / image_width,
            y_center=((self.y1 + self.y2) / 2) / image_height,
            width=self.width / image_width,
            height=self.height / image_height,
        )

    def clamp(self, image_width: int, image_height: int) -> "BoundingBox":
        """Clamp the box to image boundaries."""
        return BoundingBox(
            x1=max(0.0, min(self.x1, float(image_width))),
            y1=max(0.0, min(self.y1, float(image_height))),
            x2=max(0.0, min(self.x2, float(image_width))),
            y2=max(0.0, min(self.y2, float(image_height))),
        )

    @classmethod
    def from_canvas_object(
        cls, canvas_object: dict, scale_x: float, scale_y: float
    ) -> "BoundingBox":
        """Build a pixel-space box from a drawable-canvas rectangle."""
        left = float(canvas_object.get("left", 0.0)) * scale_x
        top = float(canvas_object.get("top", 0.0)) * scale_y
        width = float(canvas_object.get("width", 0.0)) * float(
            canvas_object.get("scaleX", 1.0)
        ) * scale_x
        height = float(canvas_object.get("height", 0.0)) * float(
            canvas_object.get("scaleY", 1.0)
        ) * scale_y
        return cls(x1=left, y1=top, x2=left + width, y2=top + height)


@dataclass(frozen=True)
class YoloBoundingBox:
    """Normalized YOLO bounding box."""

    x_center: float
    y_center: float
    width: float
    height: float

    def as_line(self, class_id: int) -> str:
        """Render the YOLO label row."""
        return (
            f"{class_id} {self.x_center:.6f} {self.y_center:.6f} "
            f"{self.width:.6f} {self.height:.6f}"
        )
