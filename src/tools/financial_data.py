"""yfinance wrapper for pulling historical revenue and market cap."""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd
import yfinance as yf

logger = logging.getLogger(__name__)


def get_financial_data(ticker_symbol: str, years: int = 5) -> dict[str, Any]:
    """Pull annual revenue and market cap for a ticker.

    Returns a dict with keys: ticker, company_name, current_market_cap,
    annual_financials (list of {fiscal_year, revenue_usd}).
    Raises ValueError if the ticker is not found.
    """
    ticker = yf.Ticker(ticker_symbol)
    info = ticker.info
    if not info or info.get("regularMarketPrice") is None:
        raise ValueError(f"Ticker '{ticker_symbol}' not found or has no data.")

    company_name = info.get("longName") or info.get("shortName", ticker_symbol)
    sector = info.get("sector")
    industry = info.get("industry")
    current_market_cap = info.get("marketCap")

    annual_financials: list[dict[str, Any]] = []
    try:
        financials = ticker.financials
        if financials is not None and not financials.empty:
            if "Total Revenue" in financials.index:
                revenue_row = financials.loc["Total Revenue"]
                for date, value in revenue_row.items():
                    if pd.notna(value):
                        fiscal_year = date.year
                        annual_financials.append(
                            {
                                "fiscal_year": fiscal_year,
                                "revenue_usd": float(value),
                            }
                        )
    except Exception:
        logger.warning("Could not retrieve financials for %s", ticker_symbol, exc_info=True)

    annual_financials.sort(key=lambda x: x["fiscal_year"])
    if len(annual_financials) > years:
        annual_financials = annual_financials[-years:]

    return {
        "ticker": ticker_symbol.upper(),
        "company_name": company_name,
        "sector": sector,
        "industry": industry,
        "current_market_cap_usd": current_market_cap,
        "annual_financials": annual_financials,
        "source": "Yahoo Finance (via yfinance)",
    }
