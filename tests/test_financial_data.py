"""Tests for the yfinance financial data tool."""

from unittest.mock import MagicMock, patch

import pandas as pd

from src.tools.financial_data import get_financial_data


def _mock_ticker(
    revenue_data: dict | None = None,
    market_cap: int | None = 500_000_000_000,
) -> MagicMock:
    """Create a mock yfinance Ticker object."""
    ticker = MagicMock()
    ticker.info = {
        "regularMarketPrice": 150.0,
        "longName": "Test Corporation",
        "shortName": "Test Corp",
        "sector": "Consumer Defensive",
        "industry": "Discount Stores",
        "marketCap": market_cap,
    }

    if revenue_data:
        dates = [pd.Timestamp(f"{year}-01-31") for year in revenue_data]
        financials = pd.DataFrame(
            {"Total Revenue": revenue_data},
            index=["Total Revenue"],
            columns=dates,
        ).T.T
        # Build it properly
        financials = pd.DataFrame(
            {date: {"Total Revenue": rev} for date, rev in zip(dates, revenue_data.values())}
        )
        ticker.financials = financials
    else:
        ticker.financials = pd.DataFrame()

    return ticker


@patch("src.tools.financial_data.yf.Ticker")
def test_get_financial_data_basic(mock_ticker_cls: MagicMock) -> None:
    dates = {2024: 109_120_000_000, 2023: 106_000_000_000, 2022: 93_000_000_000}
    timestamps = [pd.Timestamp(f"{y}-01-31") for y in dates]
    financials = pd.DataFrame(
        {"Total Revenue": list(dates.values())},
        index=timestamps,
    ).T

    ticker = MagicMock()
    ticker.info = {
        "regularMarketPrice": 150.0,
        "longName": "Target Corporation",
        "sector": "Consumer Defensive",
        "industry": "Discount Stores",
        "marketCap": 73_200_000_000,
    }
    ticker.financials = financials
    mock_ticker_cls.return_value = ticker

    result = get_financial_data("TGT", years=5)

    assert result["ticker"] == "TGT"
    assert result["company_name"] == "Target Corporation"
    assert result["sector"] == "Consumer Defensive"
    assert result["current_market_cap_usd"] == 73_200_000_000
    assert len(result["annual_financials"]) == 3
    assert result["annual_financials"][-1]["fiscal_year"] == 2024


@patch("src.tools.financial_data.yf.Ticker")
def test_get_financial_data_not_found(mock_ticker_cls: MagicMock) -> None:
    ticker = MagicMock()
    ticker.info = {"regularMarketPrice": None}
    mock_ticker_cls.return_value = ticker

    try:
        get_financial_data("INVALID")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "not found" in str(e).lower()


@patch("src.tools.financial_data.yf.Ticker")
def test_get_financial_data_empty_financials(mock_ticker_cls: MagicMock) -> None:
    ticker = MagicMock()
    ticker.info = {
        "regularMarketPrice": 50.0,
        "longName": "Small Corp",
        "marketCap": 1_000_000,
    }
    ticker.financials = pd.DataFrame()
    mock_ticker_cls.return_value = ticker

    result = get_financial_data("SMLL")
    assert result["ticker"] == "SMLL"
    assert result["annual_financials"] == []
