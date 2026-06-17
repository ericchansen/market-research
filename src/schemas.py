"""Pydantic models for structured market research output."""

from __future__ import annotations

from pydantic import BaseModel, Field


class MetricRange(BaseModel):
    """Bear/base/bull range for a predicted metric."""

    bear: float = Field(description="Conservative (downside) estimate")
    base: float = Field(description="Most likely estimate")
    bull: float = Field(description="Optimistic (upside) estimate")


class YearlyMetrics(BaseModel):
    """Financial metrics for a single fiscal year."""

    fiscal_year: int
    revenue_usd_millions: float | None = Field(default=None, description="Annual revenue in USD millions")
    market_cap_usd_millions: float | None = Field(default=None, description="Market cap in USD millions")
    physical_store_count: int | None = Field(default=None, description="Total physical store locations")
    store_count_change_yoy: int | None = Field(default=None, description="Net change in store count vs prior year")
    revenue_per_store_usd_millions: float | None = Field(
        default=None, description="Revenue divided by store count"
    )
    sources: dict[str, str] = Field(
        default_factory=dict,
        description="Data source per metric, e.g. {'financial': 'Yahoo Finance', 'store_count': 'URL'}",
    )


class AnalystConsensus(BaseModel):
    """Analyst consensus data for context."""

    revenue_estimate_usd_millions: float | None = None
    source: str | None = None
    note: str | None = None


class Prediction(BaseModel):
    """Next-year prediction with bear/base/bull ranges."""

    fiscal_year: int
    revenue_usd_millions: MetricRange
    market_cap_usd_millions: MetricRange
    physical_store_count: MetricRange
    confidence: str = Field(description="low, moderate, or high")
    methodology_summary: str
    key_assumptions: list[str]
    analyst_consensus: AnalystConsensus | None = None


class DataSources(BaseModel):
    """Attribution for where data came from."""

    financial: str = "Yahoo Finance (via yfinance)"
    store_count: str = "Web research (Bing Grounding)"


class FullResponse(BaseModel):
    """Complete market research response."""

    company: str
    ticker: str
    sector: str | None = None
    data_sources: DataSources = Field(default_factory=DataSources)
    historical: list[YearlyMetrics]
    prediction: Prediction
