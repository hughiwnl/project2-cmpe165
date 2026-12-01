# Presentation Outline (max 10 slides)

1. **Title and team.** Stock Portfolio Suggestion Engine. Add the educational disclaimer line.
2. **Problem and goal.** Suggest 4 diversified stocks from amount + risk profile. No trading, no AI at runtime.
3. **Data.** Yahoo Finance (yfinance), 1 year, adjusted close, 14 stocks across 5 sectors. Show the cleaning steps.
4. **Architecture.** The diagram from `docs/ARCHITECTURE.md`: UI → logic → data, and why we kept calculations out of Streamlit.
5. **Metrics.** The required return formula (with the $100 → $120 example) and volatility (std of daily returns × √252).
6. **Risk profiles and scoring.** The 30/70, 50/50 and 80/20 formulas, with the normalization idea. **Strategy Pattern** callout.
7. **Diversification and allocation.** The selection algorithm walk-through. Include a case where the top 4 were all one sector, and say what happened. Show the weight formula (60% equal + 40% score) and exact rounding.
8. **Live demo or screenshots.** The portfolio table, equal-weight comparison and 10% scenario.
9. **Testing and verification.** The pytest results (copy real numbers from `TEST_RESULTS.md`), the hand-calculation examples and the acceptance table.
10. **Risks, limitations, AI use and Q&A.** Top 3 risks, key limitations, and the AI disclosure in one sentence.

**Be ready to answer:** Why normalize? Why 252? Why the 15–55% weight bounds? What if Yahoo is down? What does the Strategy Pattern buy you here? What does the profile actually change?

## Extra content the assignment asks for
**Module APIs (put on slide 4 or 6):**

| Module | Main functions (inputs → output) |
|---|---|
| `validation` | `validate_investment_amount(text)` → (amount, error) · `validate_risk_profile(name)` → (name, error) |
| `data_loader` | `get_price_data()` → (prices, log, source) · `get_stock_info()` → (company/sector dict, note) · `clean_prices(raw)` → (prices, log) |
| `stock_analysis` | `historical_return(series)` → float · `annualized_volatility(series)` → float · `build_metrics_table(prices, universe)` → DataFrame |
| `portfolio_strategy` | `build_portfolio(metrics, profile)` → DataFrame (4 rows) · `select_stocks(scored)` → tickers · `calculate_weights(scores)` → weights |
| `calculations` | `dollar_allocations(amount, weights)` · `portfolio_return(weights, returns)` · `compare_with_equal_weight(...)` · `decline_scenario(amount)` |

**Acceptance-test categories (slide 9):** input validation (AC1, AC2), strategy and diversification (AC3, AC4), allocation and rounding (AC5), calculation accuracy (AC6), comparison and scenario (AC7, AC8). Report only results you actually have.

**System model (slide 4):** use the flowchart in `docs/ARCHITECTURE.md` (data flow: input → validate → load → analyze → strategy → calculate → display).
