# Stock Portfolio Suggestion Engine

A Streamlit app that suggests a four-stock portfolio from a small stock universe, based on the user's investment amount, their risk profile (Conservative, Balanced or Growth) and about one year of historical data.

> **Educational disclaimer:** This is a university project. It is **not financial advice**, it does not execute trades, and historical results do not guarantee future results. The app does **not** call any AI API. All suggestions come from deterministic Python rules.

**Team members:** Hugh Nguyen (individual project)

**Quick links:** [Report](docs/Final_Report.pdf) | [Slides](docs/Presentation.pdf) | [Loom video](https://www.loom.com/share/6c3b0d8547fb4f4aa6e4a2154e66821d) | [Test results](TEST_RESULTS.md) | [Calculation verification](CALCULATION_VERIFICATION.md) | [AI disclosure](AI_DISCLOSURE.md)

## Features
- Validates the investment amount (blank, non-numeric, zero and negative values give a friendly error).
- Three risk profiles with a transparent, normalized scoring formula.
- Always suggests exactly 4 stocks from at least 3 sectors, with weights totalling exactly 100%.
- Dollar allocations that add up exactly to the investment, with cent-level rounding handled.
- Historical portfolio return and estimated historical final value.
- Comparison with an equal-weight (25% each) portfolio of the same stocks.
- Hypothetical "all stocks fall 10%" scenario.
- Shows why each stock was chosen and how each profile changes the picks.

## Technologies
Python 3.10+, Streamlit, pandas, numpy, yfinance, pytest.

## Project structure
```
app.py                       Streamlit UI (display only)
modules/
  validation.py              input checks
  data_loader.py             download + clean prices, stock/sector table
  stock_analysis.py          historical return, volatility, normalization
  portfolio_strategy.py      3 strategies, 4-stock selection, weights, reasons
  calculations.py            rounding, portfolio return, comparison, 10% scenario
tests/                       pytest tests
data/                        prices_cache.csv (created after first download)
docs/                        Final_Report.pdf, Presentation.pdf, architecture, acceptance criteria, design pattern
screenshots/                 UI screenshots (error handling, portfolios, comparison, offline test)
CALCULATION_VERIFICATION.md  hand-calculated examples
TEST_RESULTS.md              recorded test runs
AI_DISCLOSURE.md
```

## Setup and run
```bash
python3 -m venv .venv && source .venv/bin/activate   # optional but recommended
pip install -r requirements.txt
streamlit run app.py
```

## Testing
```bash
pytest -v
```
See `TEST_RESULTS.md` for recorded results and `docs/ACCEPTANCE_CRITERIA.md` for the acceptance tests.

## Data
| Item | Detail |
|---|---|
| Source | Yahoo Finance through `yfinance` |
| Period | The most recent 1 year of daily data (`period="1y"`). The exact dates are shown in the app. |
| Prices | Adjusted closing prices (`auto_adjust=True`) |
| Universe (14 stocks) | Technology: AAPL, MSFT, NVDA. Healthcare: JNJ, PFE, UNH. Financial Services: JPM, BAC, GS. Consumer: WMT, KO (Consumer Defensive), MCD (Consumer Cyclical). Energy: XOM, CVX. Sector names are the labels Yahoo reports, so Yahoo's Consumer group appears as two sectors. |
| Sector data | The `sector` and company name Yahoo Finance reports for each ticker (`yfinance` `Ticker.info`), saved to `data/stock_info.csv`. If Yahoo returns nothing for a ticker, the cached value is used, then a fallback table in `modules/data_loader.py`. |

**Cleaning steps:** (1) remove timezone info, then drop duplicate dates (keeping the last) and sort by date; (2) treat zero or negative prices as missing; (3) drop empty rows and any stock with more than 5% missing prices; (4) forward-fill remaining small gaps; (5) drop leading rows where any stock has no price yet, so all stocks start on the same date. A successful download is cached in `data/prices_cache.csv` (prices) and `data/stock_info.csv` (sector labels). If Yahoo is unreachable later, the cache is used and the app says so.

## Formulas
- **Historical return** = (Final Adjusted Close − Initial Adjusted Close) / Initial Adjusted Close
- **Daily return** = (today − yesterday) / yesterday
- **Volatility** = sample standard deviation of daily returns × √252 (annualized). It measures how much the price swings, so it separates steady stocks from jumpy ones.
- **Normalization** = (x − min) / (max − min) across the universe. Low-volatility score = 1 − normalized volatility.
- **Portfolio return** = Σ (weight × stock historical return)
- **Estimated historical final value** = investment × (1 + portfolio return)
- **10% scenario:** loss = investment × 10%; remaining = investment − loss

## Portfolio strategy
| Profile | Score |
|---|---|
| Conservative | 30% normalized return + 70% normalized low-volatility score |
| Balanced | 50% normalized return + 50% normalized low-volatility score |
| Growth | 80% normalized return + 20% normalized low-volatility score |

**Selection.** Rank stocks by score. Go down the list and accept a stock unless doing so makes "at least 3 sectors" impossible with the slots left. This normally picks the top 4. When the top 4 are too concentrated, it swaps in the best stock from a new sector.

**Weights.** Each weight is 60% equal share plus 40% score-based share. That keeps every weight between 15% and 55%. Weights are rounded to 0.01% and dollars to cents with the largest-remainder method, so totals are exact.

The profiles are implemented as a lightweight **Strategy Pattern**. See `docs/DESIGN_PATTERN.md`.

## Links
- Report: [docs/Final_Report.pdf](docs/Final_Report.pdf) ([Google Docs version](https://docs.google.com/document/d/13iNAku7Kk0Lcl5g9mOTbQtOqJ5rwIA4ost6vB2XuYOY/edit?usp=sharing))
- Presentation: [docs/Presentation.pdf](docs/Presentation.pdf)
- Loom demo: [https://www.loom.com/share/6c3b0d8547fb4f4aa6e4a2154e66821d](https://www.loom.com/share/6c3b0d8547fb4f4aa6e4a2154e66821d)

## AI-use disclosure
Generative AI was used as a development assistant. The running app makes no AI calls. See `AI_DISCLOSURE.md`.

## Limitations
- Historical returns do not predict future returns, and this is not financial advice.
- The universe is intentionally small, and about one year is a short history.
- Historical volatility is an imperfect measure of future risk.
- Scoring weights (30/70, 50/50, 80/20, 60/40 blend) are human-designed assumptions.
- Min-max normalization is sensitive to outliers (one extreme stock compresses the others' scores).
- Sector diversification does not eliminate risk.
- Yahoo data can contain errors or gaps, or be unavailable.
- Results change as the one-year window moves.
