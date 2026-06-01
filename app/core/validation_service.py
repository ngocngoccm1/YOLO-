from app.models.bbox import BoundingBox


class AnnotationValidationError(ValueError):
    """Raised when annotation input is invalid."""


class ValidationService:
    """Validate annotation fields before saving."""

    def validate(
        self,
        bbox: BoundingBox | None,
        product_name: str,
        image_width: int,
        image_height: int,
    ) -> BoundingBox:
        if bbox is None:
            raise AnnotationValidationError("Bounding box is required.")
        if not product_name.strip():
            raise AnnotationValidationError("Product name is required.")
        if image_width <= 0 or image_height <= 0:
            raise AnnotationValidationError("Image dimensions must be positive.")

        clamped = bbox.clamp(image_width, image_height)
        if clamped.width <= 0 or clamped.height <= 0:
            raise AnnotationValidationError("Bounding box must have positive area.")
        return clamped
