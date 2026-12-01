# Project Risks and Responses

| # | Risk | Likelihood / Impact | Response |
|---|---|---|---|
| 1 | **yfinance / Yahoo unavailable or rate-limited** during a demo | Medium / High | Every successful download is cached to `data/prices_cache.csv`, and the app falls back to it and says so. **Commit the cache file before the demo.** Friendly error if neither exists. |
| 2 | **Missing or incomplete market data** (gaps, duplicates, bad prices) | Medium / Medium | `clean_prices()` removes duplicates, treats non-positive prices as missing, drops stocks with >5% missing, forward-fills small gaps. The steps are shown in the app and tested. |
| 2b | **Sector label missing from Yahoo** | Low / Medium | Per-ticker fallback to `data/stock_info.csv`, then to a built-in table. The app states which source was used. Tested with a simulated outage. |
| 3 | **Incorrect financial calculations** | Low / High | The required return formula is implemented exactly. Hand-calculated examples in `CALCULATION_VERIFICATION.md` are also automated tests. |
| 4 | **Selection logic violating the diversification rule** | Low / High | The greedy algorithm checks feasibility at every pick. A final `meets_rules` safety check raises an error rather than showing a bad portfolio. Tests force a one-sector top 4. |
| 5 | **Rounding errors** making totals ≠ 100% or ≠ investment | Medium / Medium | The largest-remainder method on integer basis points and cents. Tested on awkward amounts such as $0.01 and $99,999.99. |
| 6 | **Time constraints** | Medium / Medium | Small scope (5 modules, no ML or database). Core logic and tests were built first, UI last. |
| 7 | **Dependency / version problems** | Medium / Medium | A minimal `requirements.txt`, versions recorded in `TEST_RESULTS.md`, and a virtual-environment setup in the README. yfinance changes often, so only one function (`download_prices`) depends on it. |
| 8 | **Misleading users** (looks like advice) | Medium / Medium | Disclaimer at the top and in the limitations. Results are labelled historical or hypothetical. |
