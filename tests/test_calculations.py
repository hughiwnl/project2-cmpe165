import pandas as pd
import pytest

from modules.calculations import (allocate_units, compare_with_equal_weight, decline_scenario,
                                  dollar_allocations, equal_weights, final_value,
                                  portfolio_return, round_weights)
from modules.stock_analysis import (annualized_volatility, build_metrics_table, historical_return,
                                    min_max_normalize)


# ---- historical return: manual example $100 -> $120 = 20%
def test_historical_return_matches_manual_example():
    prices = pd.Series([100.0, 105.0, 90.0, 120.0])  # only first and last matter
    assert historical_return(prices) == pytest.approx(0.20)


def test_historical_return_negative():
    assert historical_return(pd.Series([50.0, 40.0])) == pytest.approx(-0.20)


# ---- volatility: prices 100 -> 110 -> 99 give daily returns +10% and -10%
# sample std of [0.1, -0.1] = sqrt((0.01 + 0.01) / 1) = 0.141421...; x sqrt(252) = 2.24499...
def test_volatility_matches_manual_example():
    prices = pd.Series([100.0, 110.0, 99.0])
    assert annualized_volatility(prices) == pytest.approx(0.1414213562 * 252 ** 0.5)


def test_volatility_of_constant_prices_is_zero():
    assert annualized_volatility(pd.Series([10.0] * 5)) == 0


def test_min_max_normalize_range_and_identical_values():
    result = min_max_normalize(pd.Series([2.0, 4.0, 6.0]))
    assert list(result) == [0.0, 0.5, 1.0]
    assert list(min_max_normalize(pd.Series([3.0, 3.0]))) == [0.5, 0.5]


def test_metrics_table_uses_required_return_formula():
    prices = pd.DataFrame({"AAPL": [100.0, 120.0], "MSFT": [200.0, 180.0]})
    universe = {"AAPL": ("Apple", "Technology"), "MSFT": ("Microsoft", "Technology")}
    metrics = build_metrics_table(prices, universe)
    assert metrics.loc["AAPL", "historical_return"] == pytest.approx(0.20)
    assert metrics.loc["MSFT", "historical_return"] == pytest.approx(-0.10)


# ---- portfolio return: manual four-stock example
# 40%x10% + 30%x20% + 20%x(-5%) + 10%x0% = 4% + 6% - 1% + 0% = 9%
def test_portfolio_return_matches_manual_example():
    weights = pd.Series({"A": 0.40, "B": 0.30, "C": 0.20, "D": 0.10})
    returns = pd.Series({"A": 0.10, "B": 0.20, "C": -0.05, "D": 0.00})
    assert portfolio_return(weights, returns) == pytest.approx(0.09)


def test_final_value():
    assert final_value(10_000, 0.09) == pytest.approx(10_900)
    assert final_value(10_000, -0.25) == pytest.approx(7_500)


# ---- equal-weight comparison: 25% each, return = (10+20-5+0)/4 = 6.25%
def test_equal_weights_are_25_percent_for_four_stocks():
    assert list(equal_weights(["A", "B", "C", "D"])) == [0.25] * 4


def test_equal_weight_comparison_values():
    weights = pd.Series({"A": 0.40, "B": 0.30, "C": 0.20, "D": 0.10})
    returns = pd.Series({"A": 0.10, "B": 0.20, "C": -0.05, "D": 0.00})
    result = compare_with_equal_weight(10_000, weights, returns)
    assert result["suggested_return"] == pytest.approx(0.09)
    assert result["suggested_final_value"] == pytest.approx(10_900)
    assert result["equal_return"] == pytest.approx(0.0625)
    assert result["equal_final_value"] == pytest.approx(10_625)


# ---- 10% decline scenario: $10,000 -> loss $1,000, remaining $9,000
def test_decline_scenario_manual_example():
    result = decline_scenario(10_000)
    assert result["estimated_loss"] == pytest.approx(1_000)
    assert result["remaining_value"] == pytest.approx(9_000)


def test_decline_scenario_loss_plus_remaining_equals_investment():
    result = decline_scenario(1234.56)
    assert result["estimated_loss"] + result["remaining_value"] == pytest.approx(1234.56)


# ---- rounding: totals must be exact
@pytest.mark.parametrize("investment", [10_000, 1, 0.01, 333.33, 99_999.99, 7])
def test_dollar_allocations_add_up_exactly(investment):
    weights = pd.Series({"A": 0.3333, "B": 0.3333, "C": 0.2222, "D": 0.1112})
    dollars = dollar_allocations(investment, weights)
    assert round(dollars.sum() * 100) == round(investment * 100)  # compare in whole cents
    assert (dollars >= 0).all()


def test_round_weights_total_exactly_100_percent():
    raw = pd.Series({"A": 0.123456, "B": 0.333333, "C": 0.3, "D": 0.243211})
    basis_points = allocate_units(raw, 10_000)
    assert basis_points.sum() == 10_000
    assert round_weights(raw).sum() == pytest.approx(1.0, abs=1e-12)
