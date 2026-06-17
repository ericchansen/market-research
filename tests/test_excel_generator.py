"""Tests for the Excel artifact generator."""

import os
import tempfile

from openpyxl import load_workbook

from src.schemas import (
    DataSources,
    FullResponse,
    MetricRange,
    Prediction,
    YearlyMetrics,
)
from src.tools.excel_generator import generate_excel


def _sample_response() -> FullResponse:
    return FullResponse(
        company="Target Corporation",
        ticker="TGT",
        sector="Consumer Defensive",
        data_sources=DataSources(),
        historical=[
            YearlyMetrics(
                fiscal_year=2022,
                revenue_usd_millions=93000,
                market_cap_usd_millions=68000,
                physical_store_count=1926,
                store_count_change_yoy=22,
                revenue_per_store_usd_millions=48.3,
            ),
            YearlyMetrics(
                fiscal_year=2023,
                revenue_usd_millions=106000,
                market_cap_usd_millions=73000,
                physical_store_count=1948,
                store_count_change_yoy=22,
                revenue_per_store_usd_millions=54.4,
            ),
        ],
        prediction=Prediction(
            fiscal_year=2025,
            revenue_usd_millions=MetricRange(bear=100000, base=108000, bull=115000),
            market_cap_usd_millions=MetricRange(bear=60000, base=72000, bull=85000),
            physical_store_count=MetricRange(bear=1940, base=1960, bull=1980),
            confidence="moderate",
            methodology_summary="CAGR + analyst consensus",
            key_assumptions=["Stable economy", "No major competitor disruption"],
        ),
    )


def test_generate_excel_creates_file() -> None:
    response = _sample_response()
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = generate_excel(response, output_dir=tmpdir)
        assert os.path.exists(filepath)
        assert filepath.endswith(".xlsx")
        assert "TGT" in filepath


def test_generate_excel_has_correct_sheets() -> None:
    response = _sample_response()
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = generate_excel(response, output_dir=tmpdir)
        wb = load_workbook(filepath)
        assert "Historical" in wb.sheetnames
        assert "Prediction" in wb.sheetnames


def test_generate_excel_historical_data() -> None:
    response = _sample_response()
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = generate_excel(response, output_dir=tmpdir)
        wb = load_workbook(filepath)
        ws = wb["Historical"]

        assert ws.cell(row=1, column=1).value == "Fiscal Year"
        assert ws.cell(row=2, column=1).value == 2022
        assert ws.cell(row=2, column=2).value == 93000
        assert ws.cell(row=3, column=1).value == 2023


def test_generate_excel_prediction_data() -> None:
    response = _sample_response()
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = generate_excel(response, output_dir=tmpdir)
        wb = load_workbook(filepath)
        ws = wb["Prediction"]

        assert ws.cell(row=1, column=1).value == "Metric"
        assert ws.cell(row=2, column=1).value == "Revenue (USD M)"
        assert ws.cell(row=2, column=2).value == 100000  # bear
        assert ws.cell(row=2, column=3).value == 108000  # base
        assert ws.cell(row=2, column=4).value == 115000  # bull
