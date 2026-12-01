# Stock Portfolio Suggestion Engine: Final Report (DRAFT)

> **Draft notice:** This is a starting draft. Rewrite it in your own words, fill every `[PLACEHOLDER]`, and check each claim against what you actually did. Numbers marked "from your run" must come from your own run of the app.

**Team:** [NAMES]  **Course:** [COURSE]  **Date:** [DATE]

## 1. Problem and Target Users
First-time investors often do not understand how return, risk and diversification relate. A financial-literacy organization wants a simple tool that shows the logic of building a portfolio without giving personalized advice. Our target users are beginners who enter an amount and pick a comfort level with risk (Conservative, Balanced or Growth). They then see a four-stock portfolio with a clear explanation of why it was chosen. The tool is educational only. It does not execute trades or promise returns.

## 2. Objective and Requirements
The application accepts an investment amount and a risk profile, analyzes about one year of historical prices, and suggests exactly four stocks from at least three sectors, with percentage and dollar allocations totalling 100%. It also compares the result with an equal-weight portfolio and shows a hypothetical 10% decline scenario. Invalid input (blank, non-numeric, zero, negative) must produce a clear message rather than a crash. The assignment prohibits calling an AI API at runtime, so all suggestions come from deterministic Python rules.

## 3. Scope and Assumptions
- 14 well-known stocks, fewer than the 20 allowed, across six sector labels.
- About one year of daily adjusted closing prices.
- No login, database, trading or machine learning.
- Assumption: the first and last adjusted prices in the window define the "historical return", as the assignment specifies.
- Assumption: volatility measured on the same year is a reasonable (but imperfect) stand-in for risk.

## 4. Data Source and Historical Period
Prices come from Yahoo Finance through the `yfinance` library, using `period="1y"` and `auto_adjust=True`, so closing prices are adjusted for splits and dividends. In our run the window was [START DATE] to [END DATE] (from your run: 251 trading days).

**Stock universe:** Technology (AAPL, MSFT, NVDA); Healthcare (JNJ, PFE, UNH); Financial Services (JPM, BAC, GS); Consumer (WMT, KO, MCD); Energy (XOM, CVX).

**Sector classification** uses the `sector` label Yahoo Finance reports for each ticker. Yahoo splits consumer stocks into Consumer Defensive (WMT, KO) and Consumer Cyclical (MCD), so the universe has six sector labels. Labels are saved to `data/stock_info.csv`. If Yahoo returns nothing for a ticker, the cached value is used, then a built-in fallback table.

**Cleaning steps:** (1) remove timezone information, drop duplicate dates (keep the last) and sort by date; (2) treat zero or negative prices as missing; (3) drop empty rows and any stock with more than 5% missing prices; (4) forward-fill remaining small gaps; (5) drop leading rows where any stock has no price, so all stocks start on the same date. On our run no duplicates or gaps were found [CONFIRM FROM YOUR RUN]. The cleaning is covered by automated tests with deliberately messy data.

## 5. Stock-Analysis Calculations
- **Historical return** (required): (Final adjusted close − Initial adjusted close) / Initial adjusted close. Example: $100 → $120 gives 20%.
- **Daily return:** (today − yesterday) / yesterday.
- **Volatility:** sample standard deviation of daily returns × √252. It measures day-to-day price swings. We use it because return alone cannot distinguish a steady stock from a wildly swinging one, and that is exactly the difference between the profiles.
- **Portfolio return:** Σ (weight × stock return). Estimated historical final value = investment × (1 + portfolio return). This is a historical calculation, not a forecast.

## 6. Portfolio-Suggestion Strategy
**Step 1: Normalize.** Return and volatility have different scales, so each is rescaled to 0–1 across the universe: (x − min) / (max − min). The low-volatility score is 1 − normalized volatility, so higher is always better.

**Step 2: Score by profile.**

| Profile | Meaning | Score |
|---|---|---|
| Conservative | Prefer steadiness over growth | 30% return + 70% low-volatility |
| Balanced | Treat both equally | 50% return + 50% low-volatility |
| Growth | Accept swings for higher return | 80% return + 20% low-volatility |

**Step 3: Select with a diversification guarantee.** Stocks are ranked by score. Walking down the list, a stock is accepted unless accepting it would make "at least three sectors" impossible with the slots left (sectors still needed > slots left after this pick). Usually this gives the top four. If the top four are crowded into too few sectors, lower-ranked same-sector stocks are skipped and the best stock from a new sector is taken. The algorithm cannot end with fewer than three sectors, and a final safety check enforces it.

**Step 4: Allocate.** Each weight = 60% equal share (25%) + 40% score-based share. The score-based share is measured above the weakest selected score, plus a small bonus of 0.05. This mathematically bounds every weight between 15% and 55%, so no stock is negligible or dominant. Weights are rounded to 0.01% and dollars to cents with the largest-remainder method, so they total exactly 100% and exactly the investment.

**How the profile affects the result:** the app shows each profile's four picks side by side. In our run [DESCRIBE FROM YOUR RUN, e.g. Conservative favoured KO and JNJ; Growth favoured CVX and XOM]. Conservative portfolios have lower average volatility, and Growth portfolios have higher average return. A test checks this.

**Why this strategy:** it is transparent (every number can be traced), reproducible (no randomness) and easy to explain to beginners. Its limits are listed in Section 11.

## 7. Architecture and Design
**Architecture:** a three-layer design. The UI layer is `app.py` (Streamlit). The logic layer has four pure-Python modules. The data layer is `data_loader.py`. [INSERT DIAGRAM from `docs/ARCHITECTURE.md`.] We chose it because it keeps calculations out of the UI, so every formula can be unit tested without Streamlit or the internet. It also keeps the single network dependency in one place.

| Module | Responsibility |
|---|---|
| `validation.py` | Validate the amount and profile. Return (value, error). |
| `data_loader.py` | Download and clean prices, get sectors, handle cache and fallback. |
| `stock_analysis.py` | Historical return, daily returns, volatility, normalization, metrics table. |
| `portfolio_strategy.py` | Profile scoring, four-stock selection, weights, reasons. |
| `calculations.py` | Exact rounding, dollar allocation, portfolio return, equal-weight comparison, 10% scenario. |
| `app.py` | Collect input, call the modules, display results. |

**Interaction:** `app.py` validates input, loads prices and sector labels, builds the metrics table, builds the portfolio for the chosen profile, then calls the calculation functions and renders the results. Logic modules never import the UI.

**Design pattern: Strategy.** The three profiles are interchangeable scoring strategies behind one interface (metrics in, scores out). We used a lightweight functional version: one function per profile, selected from a `STRATEGIES` dictionary. *Benefits:* adding a profile needs one function and one entry, there are no if/else chains, and each strategy is testable alone. *Trade-offs:* the interface is a convention rather than an enforced abstract class, and the three strategies currently differ only in two weights. We rejected a full class hierarchy because it would add code without adding behaviour.

## 8. Acceptance Criteria
We defined eight testable criteria (see `docs/ACCEPTANCE_CRITERIA.md`): AC1 valid input accepted; AC2 invalid input rejected with messages; AC3 all profiles give four stocks; AC4 at least three sectors; AC5 weights total 100% and dollars total the investment; AC6 calculations match hand examples; AC7 equal-weight comparison correct; AC8 10% scenario correct. [INSERT the results table. Report PASS only for what was actually tested.]

## 9. Testing and Calculation Verification
We wrote [75] automated pytest tests, split into validation, calculation and strategy/data tests. They check expected values, not just that functions run. `CALCULATION_VERIFICATION.md` contains hand examples. $100 → $120 is 20%. The four-stock weighted example is 9.0%. The equal-weight example is 6.25%. $10,000 less 10% leaves $9,000. The same numbers are asserted in the tests. A headless Streamlit run entered blank, `abc`, `0`, `-5` and `10000`. The four bad inputs each showed an error, and the valid one produced a full result. [DESCRIBE YOUR MANUAL BROWSER TESTING HERE. Only include what you did.] Test results are in `TEST_RESULTS.md`.

## 10. Project Risks and Responses
1. **Yahoo/yfinance unavailable:** prices and sector labels are cached, with a clear fallback message.
2. **Missing or bad data:** a documented, tested cleaning pipeline.
3. **Incorrect calculations:** the exact required formula, hand-verified examples that double as tests.
4. **Diversification logic fails:** feasibility checks at every pick, plus a final safety check and tests that force a one-sector top four.
5. **Rounding errors:** the largest-remainder method on integers.
6. **Dependency/version problems:** minimal requirements, and only one function depends on yfinance.

## 11. Ethical Concerns and Limitations
- Historical returns do not predict future returns. The app is educational and not financial advice, and it says so.
- One year is a short window, and the 14-stock universe is intentionally small.
- Historical volatility is an imperfect measure of future risk.
- The scoring weights (30/70, 50/50, 80/20, 60/40) are human-designed assumptions.
- Min-max normalization is sensitive to outliers. In our run NVDA was the extreme on both measures and stretched the scale.
- Sector diversification reduces concentration but does not eliminate risk. Growth can pick two stocks from one sector.
- Data may contain errors or gaps, and results change as the one-year window moves.
- A risk of misuse: users may treat the output as a recommendation. We label results as historical or hypothetical.

## 12. AI-Assisted Development
Generative AI (Claude) was used as a development assistant for understanding requirements, code, debugging, documentation, tests and explanations. The running application does not call any AI API. [DESCRIBE WHAT YOU PERSONALLY REVIEWED, CHANGED AND VERIFIED. Do not claim anything you did not do.]

## 13. Final Reflection
[WRITE THIS YOURSELF. Suggested prompts: What was hardest? What did you learn about return vs. risk? What did you change after seeing real data (we found equal-ish weights and tuned the allocation formula)? What would you do with more time, for example a longer history, more stocks, or a different risk measure? How did working as a team go?]
