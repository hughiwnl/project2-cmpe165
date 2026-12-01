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

## Manual tests still to do (by a team member)
- [ ] Open the app in a browser. Run each of the 3 profiles with $10,000 and confirm the 4 stocks, ≥3 sectors and 100% total.
- [ ] Try a cents amount such as `1234.56`, and check that the dollar column totals exactly that.
- [ ] Disconnect from the internet and check that the cached-data fallback message appears.
- [ ] Check the equal-weight table and the 10% scenario labels.
- [ ] Take screenshots into `screenshots/`.

Tester: _[name]_  Date: _[date]_
