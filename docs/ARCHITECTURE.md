# Architecture

Layered design: **UI → logic → data**. Only `app.py` imports Streamlit, and only `data_loader.py` touches the internet or the disk. Everything in between is pure, testable Python.

```mermaid
flowchart TD
    User([User]) -->|amount + risk profile| APP[app.py<br/>Streamlit UI]
    APP --> VAL[validation.py<br/>check input]
    APP --> DL[data_loader.py<br/>download + clean prices]
    DL <-->|adjusted close, 1y| YF[(Yahoo Finance<br/>yfinance)]
    DL <-->|fallback| CACHE[(data/prices_cache.csv)]
    APP --> SA[stock_analysis.py<br/>return, volatility, normalize]
    APP --> PS[portfolio_strategy.py<br/>Strategy: Conservative / Balanced / Growth<br/>select 4 stocks, weights]
    APP --> CALC[calculations.py<br/>rounding, portfolio return,<br/>equal-weight, 10% scenario]
    PS --> CALC
    SA --> DL
```

## Data flow
1. The user enters an amount and a profile, and `validation.py` accepts or rejects them.
2. `data_loader.get_price_data()` returns clean adjusted prices.
3. `stock_analysis.build_metrics_table()` gives each stock a return, a volatility and normalized scores.
4. `portfolio_strategy.build_portfolio()` scores the stocks with the chosen strategy, picks 4 across ≥3 sectors, and sets weights.
5. `calculations` computes dollars, portfolio return, final value, the equal-weight comparison and the 10% scenario.
6. `app.py` displays everything.

## Dependency rule
`app.py` may import any module. Logic modules never import `app.py`. `stock_analysis` and `portfolio_strategy` import only the pieces they need from `data_loader` (the stock table) and `calculations` (rounding).
