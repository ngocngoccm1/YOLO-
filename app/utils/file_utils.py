from pathlib import Path


def ensure_directory(path: Path) -> None:
    """Create a directory and its parents when missing."""
    path.mkdir(parents=True, exist_ok=True)


def resolve_project_path(project_root: Path, value: str) -> Path:
    """Resolve config paths relative to the project root."""
    path = Path(value)
    return path if path.is_absolute() else project_root / path
