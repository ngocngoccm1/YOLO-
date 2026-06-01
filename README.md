# Product Annotation Tool

Streamlit app for preparing a YOLO dataset to detect product-name regions on packaging images. Users browse images, draw a bounding box around the product name, enter `product_name` and optional `weight`, then save YOLO labels plus CSV/JSONL metadata.

## Install

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
streamlit run run_app.py
```

Run the independent product matcher:

```bash
streamlit run run_product_matcher.py
```

Put source images in:

```txt
data/raw_images
```

Saved outputs are written to:

```txt
dataset/images/train
dataset/labels/train
dataset/metadata/products.csv
dataset/metadata/annotations.jsonl
dataset/data.yaml
```

## Workflow

1. Open the app.
2. Select an image by using Previous image / Next image.
3. Draw one rectangle around the visible product name.
4. Enter `product_name`.
5. Optionally enter `weight`.
6. Click Save annotation.
7. Click Export data.yaml when you want to train YOLO.

If an image has already been annotated, the app loads the saved product text and bounding box from `products.csv`.

## Module Architecture

```txt
app/models
```

Domain objects and config dataclasses. `BoundingBox` converts pixel coordinates into normalized YOLO coordinates. `ProductAnnotation` serializes rows for CSV and JSONL.

```txt
app/core
```

Business services. `ImageService` scans and opens images, `ValidationService` checks bbox and text input, `AnnotationService` coordinates saving, and `ExportService` writes `data.yaml`.

```txt
app/storage
```

Persistence adapters. CSV stores the latest annotation per image, JSONL appends detailed records, and YOLO writes `.txt` label files.

```txt
app/ui
```

Streamlit UI and canvas component. It keeps image index in `st.session_state`, renders the active image, and calls service classes.

```txt
app/utils
```

Small helpers for logging, file paths, directories, and safe image loading.

```txt
modules/product_matcher
```

Independent product reconciliation module. It loads a standard Excel catalog, extracts product candidates from image filenames and optional OCR, performs accent-insensitive fuzzy matching against Vietnamese/English names and weight, shows results in a separate Streamlit UI, and exports a new Excel result file without changing the source catalog.

## Config

Edit `config/app_config.yaml` to change dataset paths, copy/reference behavior, class name, canvas width, or supported image extensions.

Default YOLO class:

```txt
0: product_name
```

## YOLO Label Example

For an image `example.jpg`, the app writes `dataset/labels/train/example.txt`:

```txt
0 0.500000 0.400000 0.300000 0.100000
```

Format:

```txt
class_id x_center y_center width height
```

All coordinates are normalized from 0 to 1 by the original image size.

## Metadata CSV Example

```csv
image_name,source_image_path,dataset_image_path,product_name,weight,class_id,x1,y1,x2,y2,yolo_x_center,yolo_y_center,yolo_width,yolo_height,annotated_at,status
example.jpg,data/raw_images/example.jpg,dataset/images/train/example.jpg,PHO BO,65G,0,100,200,500,320,0.5,0.4,0.3,0.1,2026-06-01T00:00:00+00:00,annotated
```
