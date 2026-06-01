from __future__ import annotations

from pathlib import Path

import pandas as pd

from modules.product_matcher.fuzzy_match import extract_weight, normalize_text, normalize_weight
from modules.product_matcher.models import ProductRecord


class ProductExcelLoader:
    """Load standard product records from an Excel workbook."""

    def load(self, excel_path: Path) -> list[ProductRecord]:
        """Read all workbook sheets and infer product rows."""
        if not excel_path.exists():
            raise FileNotFoundError(f"Excel file does not exist: {excel_path}")

        workbook = pd.read_excel(excel_path, sheet_name=None, header=None, engine="openpyxl")
        records: list[ProductRecord] = []
        seen: set[tuple[str, str, str]] = set()

        for sheet_name, dataframe in workbook.items():
            sheet_records = self._parse_sheet(sheet_name, dataframe)
            for record in sheet_records:
                key = (
                    normalize_text(record.product_vi),
                    normalize_text(record.product_en),
                    normalize_weight(record.weight),
                )
                if key in seen:
                    continue
                seen.add(key)
                records.append(record)
        return records

    def _parse_sheet(self, sheet_name: str, dataframe: pd.DataFrame) -> list[ProductRecord]:
        records: list[ProductRecord] = []
        for index, row in dataframe.iterrows():
            values = row.tolist()
            if not self._looks_like_product_row(values):
                continue

            text_columns = self._text_columns(values)
            if not text_columns:
                continue

            vi_column = text_columns[0]
            product_vi = str(values[vi_column]).strip()
            weight, weight_column = self._find_weight(values, start_column=vi_column + 1)
            english_candidates = [
                column
                for column in text_columns[1:]
                if weight_column is None or column < weight_column
            ]
            product_en = ""
            if english_candidates and self._looks_like_english(values[english_candidates[0]]):
                product_en = str(values[english_candidates[0]]).strip()
            if not product_vi:
                continue

            records.append(
                ProductRecord(
                    product_vi=product_vi,
                    product_en=product_en,
                    weight=normalize_weight(weight),
                    sheet_name=sheet_name,
                    row_number=int(index) + 1,
                    extra={"raw_weight": weight},
                )
            )
        return records

    def _looks_like_product_row(self, values: list[object]) -> bool:
        first = values[0] if values else None
        if not isinstance(first, (int, float)) or isinstance(first, bool):
            return False
        if pd.isna(first):
            return False
        return bool(self._text_columns(values))

    def _text_columns(self, values: list[object]) -> list[int]:
        columns: list[int] = []
        for column_index, value in enumerate(values[1:], start=1):
            if value is None or pd.isna(value):
                continue
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                continue
            text = str(value).strip()
            if len(normalize_text(text)) >= 3:
                columns.append(column_index)
        return columns

    def _looks_like_english(self, value: object) -> bool:
        text = normalize_text(value)
        if not text:
            return False
        vietnamese_markers = {"mi", "pho", "chay", "tom", "ga", "bo", "huong"}
        english_markers = {"flavour", "flavor", "noodle", "chicken", "beef", "shrimp"}
        words = set(text.split())
        return bool(words & english_markers) or not bool(words & vietnamese_markers)

    def _find_weight(self, values: list[object], start_column: int) -> tuple[object, int | None]:
        for column_index, value in enumerate(values[start_column:], start=start_column):
            if value is None or pd.isna(value):
                continue
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                if 0 < float(value) <= 10000:
                    return value, column_index
            text = str(value).strip()
            if extract_weight(text) or text.replace(",", ".").replace(".", "", 1).isdigit():
                return value, column_index
        return "", None
