"""Excel artifact generator for market research reports."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from src.schemas import FullResponse


def _apply_header_style(ws: Any, row: int, max_col: int) -> None:
    """Apply formatting to header row."""
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
    header_alignment = Alignment(horizontal="center", wrap_text=True)
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border


def generate_excel(response: FullResponse, output_dir: str | None = None) -> str:
    """Generate a formatted .xlsx workbook from a FullResponse.

    Returns the file path of the generated workbook.
    """
    wb = Workbook()

    # --- Historical sheet ---
    ws_hist: Any = wb.active
    ws_hist.title = "Historical"

    headers = [
        "Fiscal Year",
        "Revenue (USD M)",
        "Market Cap (USD M)",
        "Store Count",
        "Store Count Change YoY",
        "Revenue per Store (USD M)",
    ]
    for col, header in enumerate(headers, 1):
        ws_hist.cell(row=1, column=col, value=header)
    _apply_header_style(ws_hist, 1, len(headers))

    for row_idx, year_data in enumerate(response.historical, 2):
        ws_hist.cell(row=row_idx, column=1, value=year_data.fiscal_year)
        ws_hist.cell(row=row_idx, column=2, value=year_data.revenue_usd_millions)
        ws_hist.cell(row=row_idx, column=3, value=year_data.market_cap_usd_millions)
        ws_hist.cell(row=row_idx, column=4, value=year_data.physical_store_count)
        ws_hist.cell(row=row_idx, column=5, value=year_data.store_count_change_yoy)
        ws_hist.cell(row=row_idx, column=6, value=year_data.revenue_per_store_usd_millions)

    for col in range(1, len(headers) + 1):
        ws_hist.column_dimensions[get_column_letter(col)].width = 20

    # --- Prediction sheet ---
    ws_pred = wb.create_sheet("Prediction")

    pred = response.prediction
    pred_headers = ["Metric", "Bear", "Base", "Bull"]
    for col, header in enumerate(pred_headers, 1):
        ws_pred.cell(row=1, column=col, value=header)
    _apply_header_style(ws_pred, 1, len(pred_headers))

    metrics = [
        ("Revenue (USD M)", pred.revenue_usd_millions),
        ("Market Cap (USD M)", pred.market_cap_usd_millions),
        ("Physical Store Count", pred.physical_store_count),
    ]
    for row_idx, (label, rng) in enumerate(metrics, 2):
        ws_pred.cell(row=row_idx, column=1, value=label)
        ws_pred.cell(row=row_idx, column=2, value=rng.bear)
        ws_pred.cell(row=row_idx, column=3, value=rng.base)
        ws_pred.cell(row=row_idx, column=4, value=rng.bull)

    row_offset = len(metrics) + 3
    ws_pred.cell(row=row_offset, column=1, value="Fiscal Year")
    ws_pred.cell(row=row_offset, column=2, value=pred.fiscal_year)
    ws_pred.cell(row=row_offset + 1, column=1, value="Confidence")
    ws_pred.cell(row=row_offset + 1, column=2, value=pred.confidence)
    ws_pred.cell(row=row_offset + 2, column=1, value="Methodology")
    ws_pred.cell(row=row_offset + 2, column=2, value=pred.methodology_summary)

    if pred.key_assumptions:
        ws_pred.cell(row=row_offset + 4, column=1, value="Key Assumptions")
        _apply_header_style(ws_pred, row_offset + 4, 1)
        for i, assumption in enumerate(pred.key_assumptions):
            ws_pred.cell(row=row_offset + 5 + i, column=1, value=f"• {assumption}")

    for col in range(1, len(pred_headers) + 1):
        ws_pred.column_dimensions[get_column_letter(col)].width = 25

    # Save
    if output_dir:
        path = Path(output_dir)
    else:
        path = Path(tempfile.mkdtemp())

    filename = f"{response.ticker}_{response.company.replace(' ', '_')}_analysis.xlsx"
    filename = Path(filename).name  # strip any path traversal components
    filepath = path / filename
    wb.save(str(filepath))
    return str(filepath)
