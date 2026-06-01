from pathlib import Path

from app.core.image_service import ImageService
from app.core.validation_service import ValidationService
from app.models.annotation import ProductAnnotation
from app.models.bbox import BoundingBox
from app.models.config import AppConfig
from app.storage.csv_repository import CsvAnnotationRepository
from app.storage.jsonl_repository import JsonlAnnotationRepository
from app.storage.yolo_repository import YoloLabelRepository
from app.utils.file_utils import ensure_directory
from app.utils.logger import configure_logger


class AnnotationService:
    """Coordinate validation and persistence for product annotations."""

    def __init__(
        self,
        config: AppConfig,
        image_service: ImageService,
        validation_service: ValidationService,
        csv_repository: CsvAnnotationRepository,
        jsonl_repository: JsonlAnnotationRepository,
        yolo_repository: YoloLabelRepository,
    ) -> None:
        self.config = config
        self.image_service = image_service
        self.validation_service = validation_service
        self.csv_repository = csv_repository
        self.jsonl_repository = jsonl_repository
        self.yolo_repository = yolo_repository
        self.logger = configure_logger(self.__class__.__name__)

    def save_annotation(
        self,
        source_image_path: Path,
        product_name: str,
        weight: str,
        bbox: BoundingBox | None,
        image_width: int,
        image_height: int,
    ) -> ProductAnnotation:
        """Validate and save annotation to YOLO, CSV, and JSONL outputs."""
        ensure_directory(self.config.paths.dataset_images_dir)
        ensure_directory(self.config.paths.dataset_labels_dir)
        ensure_directory(self.config.paths.metadata_dir)

        valid_bbox = self.validation_service.validate(
            bbox=bbox,
            product_name=product_name,
            image_width=image_width,
            image_height=image_height,
        )
        dataset_image_path = self.image_service.copy_to_dataset(source_image_path)
        annotation = ProductAnnotation.create(
            image_name=source_image_path.name,
            source_image_path=source_image_path,
            dataset_image_path=dataset_image_path,
            product_name=product_name,
            weight=weight,
            class_id=self.config.dataset.class_id,
            bbox=valid_bbox,
            image_width=image_width,
            image_height=image_height,
        )

        self.yolo_repository.save(annotation)
        self.csv_repository.save(annotation)
        self.jsonl_repository.append(annotation)
        self.logger.info("Saved annotation for %s", annotation.image_name)
        return annotation

    def load_annotation(self, image_name: str) -> ProductAnnotation | None:
        """Return the latest saved annotation for an image."""
        return self.csv_repository.find_by_image_name(image_name)
