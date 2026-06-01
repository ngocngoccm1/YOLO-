# Claude / Agent Project Context

This project is a Python OOP annotation tool for building a YOLO dataset that detects product-name regions on packaging images.

## Domain

Users load packaging photos from `data/raw_images`, draw a bounding box around the product-name area, type the product name and optional weight, then save:

- YOLO label text files in `dataset/labels/train`
- copied training images in `dataset/images/train` when `copy_images` is enabled
- latest metadata rows in `dataset/metadata/products.csv`
- append-only detailed records in `dataset/metadata/annotations.jsonl`
- YOLO dataset config in `dataset/data.yaml`

The default class is:

```txt
0: product_name
```

## Architecture Rules

- Keep Python files inside the `app/` package except `run_app.py`.
- Keep code OOP and easy for CodeGraph to follow.
- Services live in `app/core` and should have one responsibility.
- Domain dataclasses live in `app/models`.
- Persistence code lives in `app/storage`.
- UI code lives in `app/ui`.
- Utilities live in `app/utils`.
- Do not hard-code dataset paths in services or UI. Read paths from `config/app_config.yaml` via `AppConfig`.
- Avoid circular dependencies. UI can depend on services; services can depend on models/storage; models should not depend on UI/storage.
- Keep type hints on public methods.
- Use `configure_logger` for basic logging.
- Validate product_name and bbox before saving.
- Preserve existing user annotations when replacing one image annotation in CSV.

## Important Behavior

- YOLO format is `class_id x_center y_center width height`.
- YOLO values must be normalized by original image width and height.
- `products.csv` stores the latest annotation per image.
- `annotations.jsonl` is append-only and can contain multiple historical saves for the same image.
- If an image is invalid or missing, the UI should show an error and allow navigation.
