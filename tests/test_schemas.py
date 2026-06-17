"""Tests for Pydantic output schemas."""

from src.schemas import (
    AnalystConsensus,
    DataSources,
    FullResponse,
    MetricRange,
    Prediction,
    YearlyMetrics,
)


def test_metric_range_creation() -> None:
    r = MetricRange(bear=100, base=110, bull=120)
    assert r.bear == 100
    assert r.base == 110
    assert r.bull == 120


def test_yearly_metrics_minimal() -> None:
    m = YearlyMetrics(fiscal_year=2024)
    assert m.fiscal_year == 2024
    assert m.revenue_usd_millions is None
    assert m.physical_store_count is None
    assert m.sources == {}


def test_yearly_metrics_full() -> None:
    m = YearlyMetrics(
        fiscal_year=2024,
        revenue_usd_millions=109120,
        market_cap_usd_millions=73200,
        physical_store_count=1948,
        store_count_change_yoy=27,
        revenue_per_store_usd_millions=56.0,
        sources={"financial": "Yahoo Finance", "store_count": "https://example.com"},
    )
    assert m.revenue_usd_millions == 109120
    assert m.store_count_change_yoy == 27


def test_prediction_creation() -> None:
    p = Prediction(
        fiscal_year=2027,
        revenue_usd_millions=MetricRange(bear=103000, base=108500, bull=114000),
        market_cap_usd_millions=MetricRange(bear=60000, base=72000, bull=85000),
        physical_store_count=MetricRange(bear=1925, base=1960, bull=2010),
        confidence="moderate",
        methodology_summary="3-year CAGR + analyst consensus",
        key_assumptions=["No recession", "Stable e-commerce mix"],
        analyst_consensus=AnalystConsensus(
            revenue_estimate_usd_millions=107800,
            source="https://finance.yahoo.com",
            note="Median of 12 analysts",
        ),
    )
    assert p.fiscal_year == 2027
    assert p.confidence == "moderate"
    assert len(p.key_assumptions) == 2
    assert p.analyst_consensus is not None
    assert p.analyst_consensus.revenue_estimate_usd_millions == 107800


def test_full_response_creation() -> None:
    resp = FullResponse(
        company="Target Corporation",
        ticker="TGT",
        sector="Consumer Defensive",
        data_sources=DataSources(),
        historical=[
            YearlyMetrics(fiscal_year=2023, revenue_usd_millions=109120),
            YearlyMetrics(fiscal_year=2024, revenue_usd_millions=107600),
        ],
        prediction=Prediction(
            fiscal_year=2025,
            revenue_usd_millions=MetricRange(bear=105000, base=110000, bull=115000),
            market_cap_usd_millions=MetricRange(bear=60000, base=70000, bull=80000),
            physical_store_count=MetricRange(bear=1940, base=1960, bull=1980),
            confidence="moderate",
            methodology_summary="CAGR extrapolation",
            key_assumptions=["Stable macro environment"],
        ),
    )
    assert resp.company == "Target Corporation"
    assert resp.ticker == "TGT"
    assert len(resp.historical) == 2
    assert resp.prediction.fiscal_year == 2025
    assert resp.data_sources.financial == "Yahoo Finance (via yfinance)"
