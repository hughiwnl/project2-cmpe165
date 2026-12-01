# Acceptance Criteria

| ID | Area | Criterion | Expected result |
|---|---|---|---|
| AC1 | User input | Entering a positive amount (e.g. `10000`, `$10,000`) and a risk profile is accepted. | No error. A portfolio is generated. |
| AC2 | Error handling | Blank, non-numeric (`abc`), zero and negative amounts are submitted. | A clear error message is shown for each. The app does not crash. No portfolio is shown. |
| AC3 | Portfolio generation | Each of Conservative, Balanced and Growth is generated. | Each produces exactly 4 distinct stocks, and the three profiles can differ. |
| AC4 | Diversification | Any generated portfolio is inspected, including a case where the top 4 scores share one sector. | At least 3 sectors are represented. |
| AC5 | Allocation | Weights and dollar allocations are summed. | Weights total exactly 100.00%. Dollars total exactly the investment, for any amount, including cents. |
| AC6 | Calculations | Historical return, portfolio return and final value are compared with the hand calculations in `CALCULATION_VERIFICATION.md`. | Historical return 100→120 = 20%. The 4-stock example = 9.0%. $10,000 → $10,900. |
| AC7 | Equal-weight comparison | The comparison uses the same four stocks at 25% each. | The example gives 6.25% / $10,625. The UI shows both returns and both final values. |
| AC8 | Scenario analysis | The 10% decline scenario is shown for $10,000. | Loss $1,000.00, remaining $9,000.00, labelled hypothetical. |

## Acceptance test results

Last updated: 2026-11-30. "Automated" means `pytest` (75 tests, all passing on this date). "AppTest" means a headless run of the real `app.py` with Streamlit's `AppTest`. Items marked **Manual TODO** still need a person to look at the app in a browser.

| ID | Evidence | Result |
|---|---|---|
| AC1 | `test_validation.py::test_positive_amounts_are_accepted`. AppTest with `10000` produced a full result page with no errors. | PASS |
| AC2 | `test_validation.py::test_bad_amounts_are_rejected_with_a_message`. AppTest with `""`, `abc`, `0` and `-5` showed an error message each, with 0 exceptions. Browser: `-5` showed "The investment amount cannot be negative." (screenshot). | PASS |
| AC3 | `test_strategy.py::test_every_profile_gives_four_stocks_in_three_sectors` (synthetic data). Browser: Conservative and Balanced each showed 4 stocks in 3 sectors (screenshots in `screenshots/`). Growth also ran in the browser: 4 stocks, 3 sectors (screenshots). | PASS (automated + browser) |
| AC4 | `test_strategy.py::test_diversification_overrides_ranking` (forces a one-sector top 4). | PASS |
| AC5 | `test_weights_total_100_percent_and_are_reasonable`, `test_dollars_equal_investment`, `test_dollar_allocations_add_up_exactly`. | PASS |
| AC6 | `test_historical_return_matches_manual_example`, `test_portfolio_return_matches_manual_example`, `test_final_value`. | PASS |
| AC7 | `test_equal_weight_comparison_values`, `test_equal_weights_are_25_percent_for_four_stocks`. Browser: the comparison table showed both returns and both final values (screenshots). | PASS (automated + browser) |
| AC8 | `test_decline_scenario_manual_example`. Browser: $1,000.00 loss, $9,000.00 remaining, labelled hypothetical (screenshots). | PASS (automated + browser) |

Re-run before submitting: `pytest -v`, then `streamlit run app.py` and walk through AC1 to AC8 yourself. Take screenshots into `screenshots/`.
