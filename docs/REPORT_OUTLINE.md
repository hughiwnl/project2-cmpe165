# Report Outline (1,500–2,000 words)

| Section | Words | Content |
|---|---|---|
| 1. Introduction | 150 | Problem, goal, educational scope, "no AI at runtime". |
| 2. Requirements and acceptance criteria | 200 | The inputs and outputs. Summarize AC1–AC8 (link `docs/ACCEPTANCE_CRITERIA.md`). |
| 3. Data | 250 | Yahoo Finance via yfinance, 1 year, adjusted close, 14 stocks / 5 sectors, hand-entered sector table and why, cleaning steps (duplicates, missing values, bad prices). |
| 4. Design and architecture | 300 | Layered architecture diagram (`docs/ARCHITECTURE.md`), responsibility of each module, separation of UI from logic. |
| 5. Portfolio strategy | 400 | Return formula (required), volatility and why it is used, normalization, 3 scoring formulas, diversification algorithm (with a worked example), weight formula and bounds, rounding method. |
| 6. Design pattern | 150 | Strategy Pattern: what, why, functional version, benefits and trade-offs (`docs/DESIGN_PATTERN.md`). |
| 7. Testing and verification | 250 | pytest categories, hand-calculated examples (`CALCULATION_VERIFICATION.md`), the acceptance table, what was manual. **Use only the real results in `TEST_RESULTS.md`.** |
| 8. Risks | 150 | Pick 4–5 from `docs/PROJECT_RISKS.md` with the responses. |
| 9. Limitations and ethics | 150 | Short history, small universe, volatility's limits, human-chosen weights, outlier-sensitive normalization, not financial advice. |
| 10. AI use and conclusion | 100 | Summarize `AI_DISCLOSURE.md` honestly (what *you* did). Lessons learned. |

**Tips:** include 1–2 screenshots and the architecture diagram. Explain one run end-to-end with real numbers from your own run. Add your own reflection, because that part must be yours.
