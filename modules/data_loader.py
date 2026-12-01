"""data_loader.py - gets historical prices and cleans them.

Data source : Yahoo Finance via the `yfinance` library.
Period      : the most recent ~1 year of daily prices (period="1y").
Prices      : adjusted closing prices (auto_adjust=True adjusts for splits/dividends).
Sector info : the `sector` and company name that Yahoo Finance reports for each ticker
              (yfinance Ticker.info), saved to data/stock_info.csv. If Yahoo gives no value
              for a ticker, the cached value is used, and then the FALLBACK table below.
Fallback    : every successful download is saved to data/prices_cache.csv. If Yahoo
              is unreachable later, the cached file is used and the UI says so.
"""
import os

import pandas as pd

# FALLBACK table: ticker -> (company name, sector), using Yahoo's own sector labels.
# Only used when Yahoo returns nothing for a ticker (see get_stock_info).
STOCK_UNIVERSE = {
    "AAPL": ("Apple Inc.", "Technology"),
    "MSFT": ("Microsoft Corporation", "Technology"),
    "NVDA": ("NVIDIA Corporation", "Technology"),
    "JNJ": ("Johnson & Johnson", "Healthcare"),
    "PFE": ("Pfizer Inc.", "Healthcare"),
    "UNH": ("UnitedHealth Group", "Healthcare"),
    "JPM": ("JPMorgan Chase & Co.", "Financial Services"),
    "BAC": ("Bank of America", "Financial Services"),
    "GS": ("Goldman Sachs Group", "Financial Services"),
    "WMT": ("Walmart Inc.", "Consumer Defensive"),
    "KO": ("Coca-Cola Company", "Consumer Defensive"),
    "MCD": ("McDonald's Corporation", "Consumer Cyclical"),
    "XOM": ("Exxon Mobil Corporation", "Energy"),
    "CVX": ("Chevron Corporation", "Energy"),
}

HISTORY_PERIOD = "1y"
MAX_MISSING_FRACTION = 0.05  # drop a stock if more than 5% of its prices are missing
INFO_CACHE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                               "data", "stock_info.csv")
CACHE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "data", "prices_cache.csv")


class DataLoadError(Exception):
    """Raised when prices cannot be downloaded and no cache exists."""


def download_prices(tickers=None, period=HISTORY_PERIOD):
    """Download adjusted closing prices. Returns a DataFrame: rows=dates, columns=tickers."""
    import yfinance as yf  # imported here so the other functions work without the library

    tickers = list(tickers or STOCK_UNIVERSE)
    raw = yf.download(tickers, period=period, auto_adjust=True, progress=False)
    if raw is None or raw.empty:
        raise DataLoadError("Yahoo Finance returned no data.")
    prices = raw["Close"]
    if isinstance(prices, pd.Series):  # happens if only one ticker was requested
        prices = prices.to_frame(tickers[0])
    return prices


def get_stock_info(tickers=None):
    """Company name + sector for each ticker, taken from Yahoo Finance.

    Returns (universe_dict, source_note) where universe_dict = {ticker: (company, sector)}.
    For each ticker: Yahoo first, then the cached CSV, then the hand-written fallback table.
    """
    tickers = list(tickers or STOCK_UNIVERSE)
    cached = {}
    if os.path.exists(INFO_CACHE_PATH):
        saved = pd.read_csv(INFO_CACHE_PATH, index_col=0)
        cached = {t: (r["company"], r["sector"]) for t, r in saved.iterrows()}

    universe, from_yahoo, from_backup = {}, 0, []
    for ticker in tickers:
        name = sector = None
        try:
            import yfinance as yf
            info = yf.Ticker(ticker).info
            name = info.get("longName") or info.get("shortName")
            sector = info.get("sector")
        except Exception:
            pass  # network/library problem: handled by the backups below
        if name and sector:
            from_yahoo += 1
        else:
            name, sector = cached.get(ticker) or STOCK_UNIVERSE[ticker]
            from_backup.append(ticker)
        universe[ticker] = (name, sector)

    pd.DataFrame.from_dict(universe, orient="index", columns=["company", "sector"]).rename_axis(
        "ticker").to_csv(INFO_CACHE_PATH)
    note = f"Company and sector labels from Yahoo Finance for {from_yahoo}/{len(tickers)} stocks"
    if from_backup:
        note += f"; cached/fallback table used for: {', '.join(from_backup)}"
    return universe, note


def clean_prices(prices):
    """Clean a raw price table. Returns (clean_prices, list_of_messages_about_what_was_done)."""
    log = []
    prices = prices.copy()

    # 1. Dates: remove timezone info, drop duplicate dates (keep the last), sort oldest->newest.
    prices.index = pd.to_datetime(prices.index)
    if prices.index.tz is not None:
        prices.index = prices.index.tz_localize(None)
    duplicates = int(prices.index.duplicated().sum())
    prices = prices[~prices.index.duplicated(keep="last")].sort_index()
    log.append(f"Removed {duplicates} duplicate date row(s).")

    # 2. Prices that are zero or negative are impossible; treat them as missing.
    prices = prices.apply(pd.to_numeric, errors="coerce")
    prices = prices.where(prices > 0)

    # 3. Drop rows with no data at all (e.g. market holidays), then drop stocks missing too much.
    prices = prices.dropna(how="all")
    missing_fraction = prices.isna().mean()
    too_missing = missing_fraction[missing_fraction > MAX_MISSING_FRACTION].index.tolist()
    prices = prices.drop(columns=too_missing)
    log.append(f"Dropped stocks with >{MAX_MISSING_FRACTION:.0%} missing prices: "
               f"{', '.join(too_missing) if too_missing else 'none'}.")

    # 4. Fill small gaps with the previous day's price (forward fill).
    gaps = int(prices.isna().sum().sum())
    prices = prices.ffill()
    log.append(f"Forward-filled {gaps} missing price value(s).")

    # 5. Rows still missing values are at the very start (nothing to copy forward).
    #    Remove them so every stock starts on the same first date.
    before = len(prices)
    prices = prices.dropna()
    log.append(f"Removed {before - len(prices)} leading row(s) where some stock had no price yet.")

    return prices, log


def get_price_data(use_cache=True):
    """Main entry point. Returns (clean_prices, cleaning_log, source_description).

    Tries a live download first; if that fails, falls back to the cached CSV.
    """
    try:
        raw = download_prices()
        os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
        raw.to_csv(CACHE_PATH)
        source = "Live download from Yahoo Finance (yfinance)"
    except Exception as download_error:  # network down, rate limit, library change...
        if use_cache and os.path.exists(CACHE_PATH):
            raw = pd.read_csv(CACHE_PATH, index_col=0, parse_dates=True)
            source = f"Cached file data/prices_cache.csv (live download failed: {download_error})"
        else:
            raise DataLoadError(
                f"Could not download price data and no cached copy exists. ({download_error})"
            ) from download_error

    prices, log = clean_prices(raw)
    if prices.shape[1] < 4 or len(prices) < 2:
        raise DataLoadError("Not enough clean price data to build a portfolio.")
    return prices, log, source
