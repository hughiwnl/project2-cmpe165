# Stock Portfolio Suggestion Engine

**Author:** Hugh Nguyen (individual project) **Course:** [COURSE NAME] **Date:** [DATE]
**Repository:** https://github.com/hughiwnl/project2-cmpe165

## 1. Problem and Target Users

First-time investors struggle to see how three ideas fit together: return (how much a stock gained), risk (how bumpy the ride was) and diversification (not putting everything in one industry). A high-return stock may swing wildly, and a portfolio concentrated in one sector is exposed to that sector's problems.

This application is an educational tool for beginners. The user enters an investment amount and chooses Conservative, Balanced or Growth. The system analyzes historical prices and suggests four stocks, showing each stock's sector, historical return, allocation percentage and dollar amount, and why it was selected. It does not trade, give professional advice, predict returns or guarantee performance.

## 2. Objective and Requirements

The objective was a simple, explainable application that demonstrates portfolio construction using real market data. It must:

- accept an investment amount and risk profile, and handle blank, non-numeric, zero and negative input without crashing;
- suggest exactly four stocks from at least three sectors, allocating 100% of the investment in percentages and dollars;
- calculate historical return, sector and weighted portfolio return;
- compare the suggestion with an equal-weight portfolio of the same stocks;
- show the hypothetical "all selected stocks decline 10%" scenario;
- avoid calling an AI API at runtime.

## 3. Scope and Assumptions

The universe is 14 well-known stocks (the limit is 20), with about one year of daily adjusted prices. There are no accounts, database, machine learning or trading. Historical return uses the first and last adjusted prices in the window, as the specification requires. I assume historical volatility is a rough, imperfect indicator of risk.

## 4. Data Source and Historical Period

Prices come from Yahoo Finance through the `yfinance` library (`period="1y"`, `auto_adjust=True`, so splits and dividends are reflected). In my final run the period was **2025-12-01 to 2026-11-30**, **251 trading days**.

Universe: Technology (AAPL, MSFT, NVDA); Healthcare (JNJ, PFE, UNH); Financial Services (JPM, BAC, GS); Consumer (WMT, KO, MCD); Energy (XOM, CVX).

**Sector classification** is the `sector` label Yahoo Finance reports for each ticker, saved in `data/stock_info.csv`. Yahoo splits consumer stocks into Consumer Defensive (WMT, KO) and Consumer Cyclical (MCD), so the data has six sector labels. If Yahoo returns nothing, the cached value and then a built-in table are used.

**Cleaning:** timezone removed; duplicate dates dropped (keeping the last); zero or negative prices treated as missing; stocks with more than 5% missing prices dropped; small gaps forward-filled; leading incomplete rows removed so every stock starts on the same date. In my run, no duplicates, gaps or dropped stocks were found. Prices are cached in `data/prices_cache.csv` for offline use.

## 5. Stock-Analysis Calculations

**Historical return** = (Final Adjusted Close − Initial Adjusted Close) / Initial Adjusted Close. Example: $100 to $120 gives (120 − 100) / 100 = 20%.

**Volatility** = standard deviation of daily returns × √252. Daily return is (today − yesterday) / yesterday, and 252 is the approximate number of trading days per year. I included volatility because two stocks can have similar returns with very different price swings, and that difference is what separates the risk profiles.

**Portfolio return** = Σ (weight × stock historical return). **Estimated historical final value** = investment × (1 + portfolio return). These describe the past only.

## 6. Portfolio-Suggestion Strategy

**Normalize.** Return and volatility have different scales, so each is rescaled to 0–1 across the universe: (x − min) / (max − min). The low-volatility score is 1 − normalized volatility, so higher is always better.

**Score by profile.**

| Profile | Meaning | Score |
|---|---|---|
| Conservative | Prefer steadiness | 30% return + 70% low-volatility |
| Balanced | Weigh both equally | 50% return + 50% low-volatility |
| Growth | Accept swings for return | 80% return + 20% low-volatility |

**Select with a diversification guarantee.** Stocks are ranked by score. Going down the list, a stock is accepted unless accepting it would make "at least three sectors" impossible with the slots left. This normally gives the top four; if they are crowded into too few sectors, the algorithm skips lower-ranked same-sector stocks for the best stock from a new sector. A final check confirms four stocks and at least three sectors.

**Allocate.** Each weight is 60% equal share (25%) plus 40% score-based share, where the score share is measured above the weakest selected stock plus a small bonus. This keeps every weight between 15% and 55%. Weights are rounded to 0.01% and dollars to cents with the largest-remainder method, so they total exactly 100% and exactly the investment.

**Results from my runs ($10,000 unless noted):**

| Profile | Stocks (weight) | Portfolio return | Equal-weight return |
|---|---|---|---|
| Conservative | KO 31.2%, JNJ 25.5%, CVX 23.4%, PFE 19.8% | +34.52% | +33.86% |
| Balanced | KO 29.0%, CVX 26.9%, JNJ 23.6%, XOM 20.6% | +39.11% | +39.22% |
| Growth ($1,234.56) | CVX, XOM, KO, JNJ | +39.81% | +39.22% |

**How the profile affected the result.** KO, JNJ and CVX appear in all three portfolios. In this period they scored well on both return and low volatility, so changing the weights could not remove them. The profile mainly changed the fourth pick: Conservative chose PFE (steady, lower return of +20.71%), while Balanced and Growth chose XOM (higher return, volatility 27.49%). Growth also moved CVX, the highest-return stock, to first place. Balanced slightly trailed its equal-weight comparison, which shows the score-based tilt is mild and not guaranteed to beat equal weighting.

I chose this strategy because every decision can be traced to a formula, with no randomness or hidden model.

## 7. Architecture and Application Design

The application uses a three-layer modular design: UI, logic and data.

```
User -> app.py (Streamlit UI)
          |-> validation.py          check amount and profile
          |-> data_loader.py  <-> Yahoo Finance / cached CSV files
          |-> stock_analysis.py      return, volatility, normalization
          |-> portfolio_strategy.py  3 strategies, selection, weights
          '-> calculations.py        rounding, portfolio return,
                                     equal-weight, 10% scenario
```

I chose this because it keeps financial calculations out of the interface, so each can be unit tested without Streamlit or the internet, and it confines network access to one module.

| Module | Responsibility |
|---|---|
| `validation.py` | Validates the amount and profile, returning (value, error). |
| `data_loader.py` | Downloads, cleans and caches prices; gets sector labels. |
| `stock_analysis.py` | Historical return, daily returns, volatility, normalization. |
| `portfolio_strategy.py` | Profile scoring, four-stock selection, weights, reasons. |
| `calculations.py` | Exact rounding, dollars, portfolio return, comparison, 10% scenario. |
| `app.py` | Collects input, calls the modules, displays results. |

`app.py` validates the input, loads data, builds the metrics, builds the portfolio for the chosen profile, calls the calculations and renders the results. Logic modules never import the UI.

**Design pattern: Strategy.** The three profiles are interchangeable scoring strategies behind one interface (metrics in, scores out), implemented as one function per profile in a `STRATEGIES` dictionary. *Benefits:* a new profile needs one function and one entry, no if/else chains, and each strategy is testable alone. *Trade-offs:* the interface is a convention rather than an enforced abstract class, and today the strategies differ only in two weights. I rejected a full class hierarchy because it would add code without adding behaviour.

## 8. Acceptance Criteria and Results

| ID | Criterion | Expected result | Result |
|---|---|---|---|
| AC1 | Enter a valid positive amount | Accepted | PASS |
| AC2 | Enter blank, text, zero or negative | Clear error, no crash | PASS |
| AC3 | Generate each profile | Exactly four stocks | PASS |
| AC4 | Check sectors | At least three | PASS |
| AC5 | Check allocations | Weights 100%, dollars equal investment | PASS |
| AC6 | Compare formulas with hand calculations | Values match | PASS |
| AC7 | Equal-weight comparison | Same four stocks at 25% | PASS |
| AC8 | 10% decline scenario | Correct loss and remaining value | PASS |

Evidence for each is in `docs/ACCEPTANCE_CRITERIA.md`. AC4 is covered by an automated test that forces a one-sector top four; in the browser, Growth selected two Energy stocks and still met the three-sector rule.

## 9. Testing and Calculation Verification

The project has **75 automated pytest tests** covering validation, calculations, strategy, diversification and data cleaning. They check expected values, and the suite passed when last run. Hand calculations are in `CALCULATION_VERIFICATION.md` and are asserted in the tests: $100 to $120 is 20%; a four-stock example gives 9.0% (equal-weight 6.25%); $10,000 less a 10% loss of $1,000 leaves $9,000.

**Application-level testing.** In the browser I ran all three profiles. I entered `-5` and saw "The investment amount cannot be negative." A run with $1,234.56 showed a 10% loss of $123.46 and remaining value of $1,111.10, which sum to the investment. A headless Streamlit run also checked blank, text, zero and negative input.

**Offline test.** With Wi-Fi off, the app still produced a portfolio from the cached prices and reported the fallback in "Data details". This test also exposed a bug: after reconnecting, the app kept showing the cached result because Streamlit's cache never expired. I fixed it with a five-minute refresh.

## 10. Project Risks and Responses

1. **Yahoo/yfinance unavailable:** prices and sectors are cached; the offline test passed.
2. **Missing or bad data:** a documented, tested cleaning pipeline.
3. **Incorrect calculations:** the exact required formula and hand-verified examples that double as tests.
4. **Diversification failure:** feasibility checks at each pick, a final safety check, and a test with a one-sector top four.
5. **Rounding errors:** largest-remainder rounding, tested on awkward amounts.
6. **Dependency problems:** few dependencies, listed in `requirements.txt`, with yfinance used in one place.

## 11. Ethical Concerns and Limitations

Users could mistake an educational portfolio for advice, so the app states it is educational and labels results as historical or hypothetical. Historical returns do not predict future returns, and one year is a short window. The 14-stock universe does not represent the market. Volatility is an imperfect measure of future risk. The scoring weights (30/70, 50/50, 80/20 and 60/40) are human-designed assumptions. Min-max normalization is sensitive to outliers. In my data NVDA was the extreme on both measures. Sector diversification reduces concentration but cannot remove market-wide risk. The profiles also overlap heavily in this period, so the app demonstrates the idea only mildly. Data can contain errors, and results change as the one-year window moves.

## 12. AI-Assisted Development

I used Claude (via Claude Code) as a development assistant for requirements, code, debugging, tests, documentation and explanations. The running application calls no generative-AI API; suggestions come from deterministic Python using historical data and fixed scoring, diversification and allocation rules. [ADD ONE OR TWO SENTENCES ON WHAT YOU PERSONALLY REVIEWED OR CHANGED, matching AI_DISCLOSURE.md.]

## 13. Final Reflection

[REWRITE IN YOUR OWN WORDS. Points from this project you could use:]

The most useful lesson was that return alone is not enough. Adding volatility showed why different investors might prefer different portfolios, but my own results showed the limit of that idea: in this one-year window, the best stocks were strong on both measures, so all three profiles shared three of four stocks. The profiles only diverge when the data contains a real risk-return trade-off. The offline test also taught me that a feature can pass in isolation and still fail in practice: the fallback worked, but the app got stuck on it. Testing the formulas by hand gave me confidence in the code. With more time I would use a longer history, more stocks and a second risk measure.
