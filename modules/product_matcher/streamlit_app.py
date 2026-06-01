from __future__ import annotations

import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from modules.product_matcher.excel_loader import ProductExcelLoader
from modules.product_matcher.export_excel import ProductMatchExcelExporter
from modules.product_matcher.matcher import ProductMatcher
from modules.product_matcher.models import ProductRecord


class ProductMatcherApp:
    """Standalone Streamlit UI for product catalog matching."""

    def __init__(self) -> None:
        self.loader = ProductExcelLoader()
        self.exporter = ProductMatchExcelExporter()

    def run(self) -> None:
        st.set_page_config(page_title="Product Matcher", layout="wide")
        st.title("Product Matcher")
        st.caption("Independent product matching against a standard Excel catalog.")

        excel_path = self._select_excel_file()
        image_paths = self._select_image_inputs()
        use_ocr = st.checkbox("Use OCR when available", value=False)

        col_a, col_b = st.columns(2)
        with col_a:
            match_threshold = st.slider("MATCH threshold", 70, 100, 85)
        with col_b:
            possible_threshold = st.slider("POSSIBLE_MATCH threshold", 40, 90, 65)

        if st.button("Run product matching", type="primary"):
            if excel_path is None:
                st.error("Please choose a standard Excel file.")
                return
            if not image_paths:
                st.error("Please choose at least one image or folder.")
                return
            self._run_matching(
                excel_path=excel_path,
                image_paths=image_paths,
                use_ocr=use_ocr,
                match_threshold=float(match_threshold),
                possible_threshold=float(possible_threshold),
            )

    def _select_excel_file(self) -> Path | None:
        st.subheader("1. Standard Excel")
        uploaded = st.file_uploader("Upload standard Excel file", type=["xlsx", "xls"])
        manual_path = st.text_input(
            "Or enter Excel path",
            value=str(self._default_excel_path()),
        )
        if uploaded:
            temp_path = Path(tempfile.gettempdir()) / uploaded.name
            temp_path.write_bytes(uploaded.getbuffer())
            return temp_path
        path = Path(manual_path.strip()) if manual_path.strip() else None
        return path if path and path.exists() else None

    def _select_image_inputs(self) -> list[Path]:
        st.subheader("2. Images")
        uploaded_images = st.file_uploader(
            "Upload one or more images",
            type=["jpg", "jpeg", "png", "bmp", "webp", "tif", "tiff"],
            accept_multiple_files=True,
        )
        folder_or_file = st.text_input(
            "Or enter an image/folder path",
            value=str(Path("data/raw_images").resolve()),
        )

        paths: list[Path] = []
        for uploaded in uploaded_images:
            temp_path = Path(tempfile.gettempdir()) / uploaded.name
            temp_path.write_bytes(uploaded.getbuffer())
            paths.append(temp_path)

        if folder_or_file.strip():
            path = Path(folder_or_file.strip())
            if path.exists():
                paths.append(path)
        return paths

    def _run_matching(
        self,
        excel_path: Path,
        image_paths: list[Path],
        use_ocr: bool,
        match_threshold: float,
        possible_threshold: float,
    ) -> None:
        with st.spinner("Loading product catalog..."):
            products = self._load_products_cached(str(excel_path))
        st.info(f"Loaded {len(products)} standard products.")

        matcher = ProductMatcher(
            products=products,
            match_threshold=match_threshold,
            possible_threshold=possible_threshold,
            use_ocr=use_ocr,
        )
        with st.spinner("Matching images..."):
            results = matcher.match_paths(image_paths)

        dataframe = pd.DataFrame([result.to_dict() for result in results])
        st.subheader("Results")
        st.dataframe(dataframe, use_container_width=True)

        output_path = Path("product_matching_result.xlsx").resolve()
        self.exporter.export(results, output_path)
        st.success(f"Exported: {output_path}")
        with output_path.open("rb") as file:
            st.download_button(
                label="Download product_matching_result.xlsx",
                data=file,
                file_name=output_path.name,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

    @st.cache_data(show_spinner=False)
    def _load_products_cached(_self, excel_path: str) -> list[ProductRecord]:
        return ProductExcelLoader().load(Path(excel_path))

    def _default_excel_path(self) -> Path:
        candidates = list(Path("..").resolve().glob("13.05.26 DSSP*.xlsx"))
        return candidates[0] if candidates else Path("")
