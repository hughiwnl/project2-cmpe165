# Calculation Verification

Each hand calculation below is also an automated test in `tests/test_calculations.py`, so the program's output is checked against these numbers.

## 1. Historical return (required formula)
Initial price = $100, final price = $120.

(120 − 100) / 100 = 20 / 100 = **0.20 = 20%**
Test: `test_historical_return_matches_manual_example`

A price drop: ($40 − $50) / $50 = **−20%**. Test: `test_historical_return_negative`

## 2. Volatility
Prices 100 → 110 → 99 give daily returns +10% (110/100 − 1) and −10% (99/110 − 1).
Mean = 0. Sample variance = (0.1² + (−0.1)²) / (2 − 1) = 0.02. Daily std = √0.02 = 0.141421.
Annualized = 0.141421 × √252 = 0.141421 × 15.8745 = **2.2450** (225%).
Test: `test_volatility_matches_manual_example`

## 3. Four-stock weighted portfolio return
| Stock | Weight | Historical return | Weight × return |
|---|---|---|---|
| A | 40% | 10% | 4.0% |
| B | 30% | 20% | 6.0% |
| C | 20% | −5% | −1.0% |
| D | 10% | 0% | 0.0% |
| **Total** | 100% | | **9.0%** |

Estimated historical final value on $10,000 = 10,000 × (1 + 0.09) = **$10,900**.
Tests: `test_portfolio_return_matches_manual_example`, `test_final_value`

## 4. Equal-weight comparison (same four stocks, 25% each)
0.25 × 10% + 0.25 × 20% + 0.25 × (−5%) + 0.25 × 0% = 2.5% + 5% − 1.25% + 0% = **6.25%**
Final value = 10,000 × 1.0625 = **$10,625**.
Versus suggested: 9.0% / $10,900.
Test: `test_equal_weight_comparison_values`

## 5. 10% decline scenario
Investment $10,000:
- Loss = 10,000 × 10% = **$1,000**
- Remaining = 10,000 − 1,000 = **$9,000**

Test: `test_decline_scenario_manual_example`

## 6. Normalization and scoring
Values [2, 4, 6] → (x − 2) / (6 − 2) = [0, 0.5, 1]. Test: `test_min_max_normalize_range_and_identical_values`

A stock with normalized return 1.0 and normalized low-volatility 0.5:
- Conservative: 0.3 × 1.0 + 0.7 × 0.5 = 0.65
- Balanced: 0.5 × 1.0 + 0.5 × 0.5 = 0.75
- Growth: 0.8 × 1.0 + 0.2 × 0.5 = 0.90

Test: `test_score_formula_matches_manual_calculation`

## 7. Rounding
Weights that don't divide evenly (for example 0.3333, 0.3333, 0.2222, 0.1112) are rounded with the largest-remainder method, so basis points total exactly 10,000 (100.00%) and dollars total exactly the investment in cents.
Tests: `test_dollar_allocations_add_up_exactly`, `test_round_weights_total_exactly_100_percent`
