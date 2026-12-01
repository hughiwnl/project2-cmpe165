"""stock_analysis.py - turns a price table into per-stock numbers (return, volatility, scores).

All functions here are pure: same input -> same output, no internet, no Streamlit.
"""
import numpy as np
import pandas as pd

from modules.data_loader import STOCK_UNIVERSE

TRADING_DAYS_PER_YEAR = 252


def historical_return(prices):
    """REQUIRED FORMULA: (final adjusted close - initial adjusted close) / initial adjusted close.

    `prices` is one stock's price series ordered oldest -> newest.
    Returns a decimal (0.20 means +20%).
    """
    initial_price = prices.iloc[0]
    final_price = prices.iloc[-1]
    return (final_price - initial_price) / initial_price


def daily_returns(prices):
    """Day-to-day percentage change: (today - yesterday) / yesterday."""
    return prices.pct_change().dropna()


def annualized_volatility(prices):
    """Volatility = standard deviation of daily returns x sqrt(252).

    A bigger number means the price swings more from day to day (riskier).
    Sample standard deviation (ddof=1) is used; sqrt(252) scales daily -> yearly.
    """
    return daily_returns(prices).std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR)


def min_max_normalize(values):
    """Rescale a Series to the 0..1 range: (x - min) / (max - min).

    If every value is identical there is nothing to compare, so return 0.5 for all.
    """
    low, high = values.min(), values.max()
    if high == low:
        return pd.Series(0.5, index=values.index)
    return (values - low) / (high - low)


def build_metrics_table(prices, universe=STOCK_UNIVERSE):
    """One row per stock with its return, volatility and normalized scores.

    Columns: company, sector, historical_return, volatility, norm_return, norm_low_vol
      norm_return  : 1 = best return in the universe, 0 = worst
      norm_low_vol : 1 = LOWEST volatility in the universe, 0 = highest (so higher = better)
    """
    rows = {}
    for ticker in prices.columns:
        company, sector = universe[ticker]
        rows[ticker] = {
            "company": company,
            "sector": sector,
            "historical_return": historical_return(prices[ticker]),
            "volatility": annualized_volatility(prices[ticker]),
        }
    metrics = pd.DataFrame.from_dict(rows, orient="index")
    metrics["norm_return"] = min_max_normalize(metrics["historical_return"])
    metrics["norm_low_vol"] = 1 - min_max_normalize(metrics["volatility"])
    return metrics
