# Test Results

## Automated tests (pytest)
- Command: `pytest -v` (from the project folder, using the `.venv` environment)
- Date: 2026-11-30
- Environment: Python 3.13.7, pandas 3.1.2, numpy 2.5.5, streamlit 1.67.0, yfinance 1.8.0, pytest 9.2.0
- Result: **75 passed, 0 failed**

| File | Tests | What it checks |
|---|---|---|
| `tests/test_validation.py` | 24 | Valid amounts accepted. Blank, text, zero, negative, nan/inf and huge amounts rejected with messages. Risk profile validation. |
| `tests/test_calculations.py` | 19 | Historical return, volatility, normalization, portfolio return, final value, equal-weight comparison, 10% scenario, exact rounding. |
| `tests/test_strategy.py` | 32 | Sector labels come from Yahoo, with fallback when it fails. All 3 profiles give 4 stocks in ≥3 sectors. Diversification overrides ranking. Weights total 100% and stay in 15–55%. Dollars equal the investment. Score formulas. Reproducibility. Data cleaning. |

Tests use hand-built data, so they do not need the internet.

## Headless UI check (Streamlit AppTest)
Ran the real `app.py` with live data, entering each value and clicking **Generate Portfolio**:

| Input | Exceptions | Outcome |
|---|---|---|
| (blank) | 0 | Error: "Please enter an investment amount (it cannot be blank)." |
| `abc` | 0 | Error: "The investment amount must be a number, for example 10000." |
| `0` | 0 | Error: "The investment amount cannot be zero." |
| `-5` | 0 | Error: "The investment amount cannot be negative." |
| `10000` | 0 | Full result page (9 section headers), no errors |

## Live-data run (2026-11-30)
Data was downloaded from Yahoo Finance for 2025-12-01 to 2026-11-30 (251 rows × 14 stocks). The cleaning step found 0 duplicates, 0 gaps and 0 dropped stocks. Each profile returned 4 stocks. Because the data changes with the date, rerun the app to see your own numbers.

## Manual browser tests (Hugh Nguyen, 2026-12-01)
- [x] Ran Conservative and Balanced with $10,000 in the browser. Each gave 4 stocks, 3 sectors (Consumer Defensive, Energy, Healthcare) and "Total allocated: $10,000.00". Conservative: KO, JNJ, CVX, PFE (+34.52%). Balanced: KO, CVX, JNJ, XOM (+39.11%).
- [x] Ran Growth in the browser with $1,234.56 (screenshots `growth_*.png`): 4 stocks (CVX, XOM, KO, JNJ) in 3 sectors (Energy, Consumer Defensive, Healthcare). Portfolio return +39.81% vs equal-weight +39.22%; final value $1,726.06 vs $1,718.70.
- [ ] Try a cents amount such as `1234.56`, and check that the dollar column totals exactly that. Partly done: the Growth run above used $1,234.56 and the 10% scenario showed loss $123.46 and remaining $1,111.10 (sum $1,234.56). Still to confirm: the "Total allocated" line under the chart.
- [x] Offline test (2026-12-01): with the network off, the app still produced a portfolio. "Data details" showed "Cached file data/prices_cache.csv (live download failed: Yahoo Finance returned no data.)", the same period (2025-12-01 to 2026-11-30), and sector labels from the cached/fallback table for all 14 stocks. Screenshot: `screenshots/offline_fallback_data_details.png`.
- [x] Checked the equal-weight table and the 10% scenario labels. Conservative: suggested +34.52% vs equal-weight +33.86%. Balanced: suggested +39.11% vs equal-weight +39.22%. Scenario for $10,000: loss $1,000.00, remaining $9,000.00, labelled hypothetical.
- [x] Entered `-5` in the browser: the error "The investment amount cannot be negative." appeared and the app did not crash.
- [x] Screenshots saved in `screenshots/` (Conservative and Balanced sets).

Observation: the three profiles overlap (KO and JNJ appear in all three). In this period, KO, JNJ and CVX scored well on both return and low volatility, so changing the weights moves only the fourth pick.

Tester: Hugh Nguyen  Date: 2026-12-01
