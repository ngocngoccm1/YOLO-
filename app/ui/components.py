from __future__ import annotations

from pathlib import Path

from PIL import Image
from streamlit_drawable_canvas import st_canvas

from app.models.annotation import ProductAnnotation
from app.models.bbox import BoundingBox
from app.models.config import UiConfig


class CanvasComponent:
    """Render the image annotation canvas."""

    def __init__(self, ui_config: UiConfig) -> None:
        self.ui_config = ui_config

    def render(
        self, image: Image.Image, image_path: Path, annotation: ProductAnnotation | None
    ) -> tuple[BoundingBox | None, int, int]:
        """Render a rectangle drawing canvas and return the latest bbox."""
        original_width, original_height = image.size
        canvas_width = min(self.ui_config.canvas_width, original_width)
        scale = canvas_width / original_width
        canvas_height = int(original_height * scale)
        resized_image = image.resize((canvas_width, canvas_height))

        canvas_result = st_canvas(
            fill_color="rgba(225, 29, 72, 0.16)",
            stroke_width=2,
            stroke_color="#e11d48",
            background_image=resized_image,
            update_streamlit=True,
            height=canvas_height,
            width=canvas_width,
            drawing_mode="rect",
            initial_drawing=self._to_initial_drawing(annotation, scale),
            key=f"canvas_{image_path.name}",
        )

        bbox = self._extract_latest_bbox(
            canvas_result.json_data,
            scale_x=original_width / canvas_width,
            scale_y=original_height / canvas_height,
        )
        return bbox, original_width, original_height

    def _to_initial_drawing(
        self, annotation: ProductAnnotation | None, scale: float
    ) -> dict | None:
        if annotation is None:
            return None

        bbox = annotation.bbox
        return {
            "version": "4.4.0",
            "objects": [
                {
                    "type": "rect",
                    "left": bbox.x1 * scale,
                    "top": bbox.y1 * scale,
                    "width": bbox.width * scale,
                    "height": bbox.height * scale,
                    "fill": "rgba(225, 29, 72, 0.16)",
                    "stroke": "#e11d48",
                    "strokeWidth": 2,
                }
            ],
        }

    def _extract_latest_bbox(
        self, json_data: dict | None, scale_x: float, scale_y: float
    ) -> BoundingBox | None:
        if not json_data:
            return None

        objects = json_data.get("objects", [])
        rectangles = [obj for obj in objects if obj.get("type") == "rect"]
        if not rectangles:
            return None
        return BoundingBox.from_canvas_object(rectangles[-1], scale_x, scale_y)
