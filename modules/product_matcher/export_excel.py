from __future__ import annotations

from pathlib import Path

import pandas as pd

from modules.product_matcher.models import MatchResult


class ProductMatchExcelExporter:
    """Export product matching results to a new Excel file."""

    def export(self, results: list[MatchResult], output_path: Path) -> Path:
        """Write results without modifying the source catalog workbook."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        dataframe = pd.DataFrame([result.to_dict() for result in results])
        dataframe.to_excel(output_path, index=False, engine="openpyxl")
        return output_path
