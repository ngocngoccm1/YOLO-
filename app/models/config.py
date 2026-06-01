from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from app.utils.file_utils import resolve_project_path


@dataclass(frozen=True)
class PathConfig:
    raw_images_dir: Path
    dataset_images_dir: Path
    dataset_labels_dir: Path
    metadata_dir: Path
    metadata_csv: Path
    annotations_jsonl: Path
    data_yaml: Path


@dataclass(frozen=True)
class DatasetConfig:
    copy_images: bool
    split: str
    class_id: int
    class_name: str


@dataclass(frozen=True)
class UiConfig:
    auto_advance_after_save: bool
    canvas_width: int
    image_extensions: tuple[str, ...]


@dataclass(frozen=True)
class AppConfig:
    """Application configuration loaded from YAML."""

    project_root: Path
    paths: PathConfig
    dataset: DatasetConfig
    ui: UiConfig

    @classmethod
    def from_yaml(cls, config_path: Path) -> "AppConfig":
        """Load and validate app settings from a YAML file."""
        if not config_path.exists():
            raise FileNotFoundError(f"Config file does not exist: {config_path}")

        project_root = config_path.parent.parent
        with config_path.open("r", encoding="utf-8") as file:
            raw = yaml.safe_load(file) or {}

        path_values = raw.get("paths", {})
        dataset_values = raw.get("dataset", {})
        app_values = raw.get("app", {})

        paths = PathConfig(
            raw_images_dir=resolve_project_path(project_root, path_values["raw_images_dir"]),
            dataset_images_dir=resolve_project_path(
                project_root, path_values["dataset_images_dir"]
            ),
            dataset_labels_dir=resolve_project_path(
                project_root, path_values["dataset_labels_dir"]
            ),
            metadata_dir=resolve_project_path(project_root, path_values["metadata_dir"]),
            metadata_csv=resolve_project_path(project_root, path_values["metadata_csv"]),
            annotations_jsonl=resolve_project_path(
                project_root, path_values["annotations_jsonl"]
            ),
            data_yaml=resolve_project_path(project_root, path_values["data_yaml"]),
        )
        dataset = DatasetConfig(
            copy_images=bool(dataset_values.get("copy_images", True)),
            split=str(dataset_values.get("split", "train")),
            class_id=int(dataset_values.get("class_id", 0)),
            class_name=str(dataset_values.get("class_name", "product_name")),
        )
        ui = UiConfig(
            auto_advance_after_save=bool(app_values.get("auto_advance_after_save", True)),
            canvas_width=int(app_values.get("canvas_width", 900)),
            image_extensions=tuple(
                extension.lower()
                for extension in app_values.get("image_extensions", [".jpg", ".png"])
            ),
        )
        return cls(project_root=project_root, paths=paths, dataset=dataset, ui=ui)
