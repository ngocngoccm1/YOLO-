from __future__ import annotations

from pathlib import Path

import streamlit as st

from app.core.annotation_service import AnnotationService
from app.core.export_service import ExportService
from app.core.image_service import ImageService
from app.core.validation_service import AnnotationValidationError, ValidationService
from app.models.config import AppConfig
from app.storage.csv_repository import CsvAnnotationRepository
from app.storage.jsonl_repository import JsonlAnnotationRepository
from app.storage.yolo_repository import YoloLabelRepository
from app.ui.components import CanvasComponent
from app.utils.logger import configure_logger


class ProductAnnotationApp:
    """Streamlit app for creating YOLO product-name annotations."""

    def __init__(self, config_path: Path | None = None) -> None:
        project_root = Path(__file__).resolve().parents[2]
        self.config = AppConfig.from_yaml(config_path or project_root / "config/app_config.yaml")
        self.logger = configure_logger(self.__class__.__name__)
        self.image_service = ImageService(self.config)
        self.csv_repository = CsvAnnotationRepository(self.config.paths.metadata_csv)
        self.annotation_service = AnnotationService(
            config=self.config,
            image_service=self.image_service,
            validation_service=ValidationService(),
            csv_repository=self.csv_repository,
            jsonl_repository=JsonlAnnotationRepository(self.config.paths.annotations_jsonl),
            yolo_repository=YoloLabelRepository(self.config.paths.dataset_labels_dir),
        )
        self.export_service = ExportService(self.config)
        self.canvas = CanvasComponent(self.config.ui)

    def run(self) -> None:
        """Render the full application."""
        st.set_page_config(page_title="Product YOLO Annotation", layout="wide")
        st.title("Product Name Annotation")
        st.caption("Draw one bounding box around the product name, then save YOLO labels.")

        images = self.image_service.list_images()
        self._initialize_session(images)
        self._render_sidebar(images)

        if not images:
            st.info(f"Put images into: {self.config.paths.raw_images_dir}")
            return

        image_path = images[st.session_state.current_index]
        annotation = self.annotation_service.load_annotation(image_path.name)
        self._render_current_image(image_path, annotation, len(images))

    def _initialize_session(self, images: list[Path]) -> None:
        if "current_index" not in st.session_state:
            st.session_state.current_index = 0
        if images:
            st.session_state.current_index = min(st.session_state.current_index, len(images) - 1)
        else:
            st.session_state.current_index = 0

    def _render_sidebar(self, images: list[Path]) -> None:
        with st.sidebar:
            st.header("Dataset")
            st.write(f"Raw images: `{self.config.paths.raw_images_dir}`")
            st.write(f"Images found: `{len(images)}`")
            if st.button("Export data.yaml", use_container_width=True):
                output_path = self.export_service.export_data_yaml()
                st.success(f"Exported: {output_path}")

    def _render_current_image(
        self, image_path: Path, annotation, image_count: int
    ) -> None:
        st.subheader(f"{st.session_state.current_index + 1}/{image_count}: {image_path.name}")

        try:
            image = self.image_service.open_image(image_path)
        except (FileNotFoundError, ValueError) as exc:
            self.logger.exception("Failed to open image %s", image_path)
            st.error(str(exc))
            self._render_navigation(image_count)
            return

        left_col, right_col = st.columns([3, 1])
        with left_col:
            bbox, image_width, image_height = self.canvas.render(image, image_path, annotation)

        with right_col:
            default_product_name = annotation.product_name if annotation else ""
            default_weight = annotation.weight if annotation else ""
            product_name = st.text_input(
                "product_name",
                value=default_product_name,
                key=f"product_name_{image_path.name}",
            )
            weight = st.text_input(
                "weight",
                value=default_weight,
                key=f"weight_{image_path.name}",
            )

            if annotation:
                st.success("Existing annotation loaded.")
                st.write(f"YOLO: `{annotation.yolo_bbox.as_line(annotation.class_id)}`")

            if st.button("Save annotation", type="primary", use_container_width=True):
                self._save_current_annotation(
                    image_path=image_path,
                    product_name=product_name,
                    weight=weight,
                    bbox=bbox,
                    image_width=image_width,
                    image_height=image_height,
                    image_count=image_count,
                )

            self._render_navigation(image_count)

    def _save_current_annotation(
        self,
        image_path: Path,
        product_name: str,
        weight: str,
        bbox,
        image_width: int,
        image_height: int,
        image_count: int,
    ) -> None:
        try:
            annotation = self.annotation_service.save_annotation(
                source_image_path=image_path,
                product_name=product_name,
                weight=weight,
                bbox=bbox,
                image_width=image_width,
                image_height=image_height,
            )
        except AnnotationValidationError as exc:
            st.error(str(exc))
            return
        except OSError as exc:
            self.logger.exception("Failed to persist annotation for %s", image_path)
            st.error(f"Could not save annotation: {exc}")
            return

        st.success(f"Saved {annotation.image_name}")
        if self.config.ui.auto_advance_after_save:
            self._go_next(image_count)
            st.rerun()

    def _render_navigation(self, image_count: int) -> None:
        previous_col, next_col, skip_col = st.columns(3)
        with previous_col:
            if st.button("Previous image", use_container_width=True):
                self._go_previous()
                st.rerun()
        with next_col:
            if st.button("Next image", use_container_width=True):
                self._go_next(image_count)
                st.rerun()
        with skip_col:
            if st.button("Skip image", use_container_width=True):
                self._go_next(image_count)
                st.rerun()

    def _go_previous(self) -> None:
        st.session_state.current_index = max(0, st.session_state.current_index - 1)

    def _go_next(self, image_count: int) -> None:
        st.session_state.current_index = min(
            max(0, image_count - 1), st.session_state.current_index + 1
        )
