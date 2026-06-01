# Huong dan tai project ve va chay

Repo nay la tool annotation anh bang Streamlit de tao dataset YOLO cho bai toan khoanh vung ten san pham tren bao bi.

## 1. Clone repo

```bash
git clone https://github.com/ngocngoccm1/YOLO-.git
cd YOLO-
```

## 2. Tao moi truong ao

Tren Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Neu PowerShell chan activate, co the chay truc tiep bang Python trong venv:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run run_app.py
```

## 3. Cai thu vien

```bash
pip install -r requirements.txt
```

Project pin cap thu vien on dinh:

```txt
streamlit==1.31.1
streamlit-drawable-canvas==0.9.3
```

Cap nay tranh loi `image_to_url` cua `streamlit-drawable-canvas` voi cac ban Streamlit moi.

## 4. Them anh can annotate

Copy anh vao thu muc:

```txt
data/raw_images/
```

Ho tro cac dinh dang mac dinh:

```txt
.jpg, .jpeg, .png, .bmp, .webp
```

## 5. Chay app

```bash
streamlit run run_app.py
```

Mo trinh duyet tai:

```txt
http://localhost:8501
```

Neu muon chay module doi soat san pham doc lap:

```bash
streamlit run run_product_matcher.py
```

Module nay khong dung chung luong annotation. Ban chon file Excel chuan, chon mot anh hoac folder anh, sau do bam `Run product matching`.

## 6. Cach annotate

1. App se doc anh trong `data/raw_images`.
2. Ve bounding box quanh vung chua ten san pham.
3. Nhap `product_name`.
4. Nhap `weight` neu co, co the de trong.
5. Bam `Save annotation`.
6. Dung `Next image`, `Previous image`, hoac `Skip image` de di chuyen.
7. Bam `Export data.yaml` de tao file cau hinh train YOLO.

## 7. Output sau khi save

Anh train:

```txt
dataset/images/train/
```

YOLO labels:

```txt
dataset/labels/train/
```

Metadata:

```txt
dataset/metadata/products.csv
dataset/metadata/annotations.jsonl
```

YOLO data config:

```txt
dataset/data.yaml
```

Vi du YOLO label:

```txt
0 0.500000 0.400000 0.300000 0.100000
```

Trong do:

```txt
class_id x_center y_center width height
```

Tat ca toa do duoc normalize tu 0 den 1 theo kich thuoc anh goc.

## 8. Doi soat san pham voi Excel chuan

Input:

```txt
File Excel chuan
Mot anh hoac mot folder anh
```

Output:

```txt
product_matching_result.xlsx
```

Cot ket qua:

```txt
file_name
image_path
product_name_detected
weight_detected
matched_product_vi
matched_product_en
matched_weight
match_score
status
reason
processed_time
```

Trang thai:

```txt
MATCH
POSSIBLE_MATCH
NOT_FOUND
ERROR
```

Ghi chu OCR: module co checkbox `Use OCR when available`. Neu muon OCR that su, may can cai them Tesseract OCR executable. Neu khong bat OCR, module van doi soat dua tren ten file anh.
