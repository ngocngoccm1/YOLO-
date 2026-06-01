from pathlib import Path

from PIL import Image, UnidentifiedImageError


def open_image(path: Path) -> Image.Image:
    """Open an image and raise a clear error when the file is invalid."""
    if not path.exists():
        raise FileNotFoundError(f"Image file does not exist: {path}")

    try:
        image = Image.open(path)
        image.load()
        return image.convert("RGB")
    except UnidentifiedImageError as exc:
        raise ValueError(f"Unsupported or corrupted image file: {path}") from exc
