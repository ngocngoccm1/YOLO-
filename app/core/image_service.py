from pathlib import Path
from shutil import copy2

from PIL import Image

from app.models.config import AppConfig
from app.utils.file_utils import ensure_directory
from app.utils.image_utils import open_image


class ImageService:
    """Scan, open, and copy raw product images."""

    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def list_images(self) -> list[Path]:
        """Return supported image files in the raw image directory."""
        raw_dir = self.config.paths.raw_images_dir
        ensure_directory(raw_dir)
        extensions = self.config.ui.image_extensions
        return sorted(
            path
            for path in raw_dir.iterdir()
            if path.is_file() and path.suffix.lower() in extensions
        )

    def open_image(self, path: Path) -> Image.Image:
        """Open a supported image."""
        return open_image(path)

    def get_dataset_image_path(self, source_image_path: Path) -> Path:
        """Return the dataset image path according to copy/reference config."""
        if not self.config.dataset.copy_images:
            return source_image_path
        return self.config.paths.dataset_images_dir / source_image_path.name

    def copy_to_dataset(self, source_image_path: Path) -> Path:
        """Copy raw image to the YOLO dataset image directory."""
        dataset_path = self.get_dataset_image_path(source_image_path)
        if not self.config.dataset.copy_images:
            return dataset_path

        ensure_directory(dataset_path.parent)
        copy2(source_image_path, dataset_path)
        return dataset_path
