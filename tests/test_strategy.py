import pandas as pd
import pytest

from modules.calculations import dollar_allocations
from modules.data_loader import STOCK_UNIVERSE, clean_prices
from modules.portfolio_strategy import (STRATEGIES, build_portfolio, calculate_weights,
                                        compare_profiles, meets_rules, score_stocks,
                                        select_stocks)

PROFILES = ["Conservative", "Balanced", "Growth"]


def make_metrics(rows):
    """rows: {ticker: (sector, return, volatility)} -> metrics table like the real one."""
    df = pd.DataFrame.from_dict(rows, orient="index", columns=["sector", "historical_return", "volatility"])
    df["company"] = df.index + " Inc."
    span_r = df["historical_return"].max() - df["historical_return"].min()
    span_v = df["volatility"].max() - df["volatility"].min()
    df["norm_return"] = (df["historical_return"] - df["historical_return"].min()) / span_r
    df["norm_low_vol"] = 1 - (df["volatility"] - df["volatility"].min()) / span_v
    return df


@pytest.fixture
def varied_metrics():
    return make_metrics({
        "T1": ("Tech", 0.40, 0.35), "T2": ("Tech", 0.30, 0.30), "T3": ("Tech", 0.25, 0.28),
        "H1": ("Health", 0.05, 0.15), "H2": ("Health", -0.05, 0.20), "H3": ("Health", 0.10, 0.18),
        "F1": ("Fin", 0.20, 0.25), "F2": ("Fin", 0.15, 0.22),
        "C1": ("Cons", 0.08, 0.12), "C2": ("Cons", 0.12, 0.14),
        "E1": ("Energy", 0.02, 0.30),
    })


@pytest.fixture
def tech_dominated_metrics():
    """Top-4 by score are ALL Tech, so the diversification rule must override the ranking."""
    return make_metrics({
        "T1": ("Tech", 0.60, 0.10), "T2": ("Tech", 0.55, 0.11), "T3": ("Tech", 0.50, 0.12),
        "T4": ("Tech", 0.48, 0.13),
        "H1": ("Health", 0.00, 0.30), "F1": ("Fin", 0.02, 0.28), "C1": ("Cons", -0.05, 0.35),
    })


@pytest.mark.parametrize("profile", PROFILES)
def test_every_profile_gives_four_stocks_in_three_sectors(varied_metrics, profile):
    portfolio = build_portfolio(varied_metrics, profile)
    assert len(portfolio) == 4
    assert portfolio.index.is_unique
    assert portfolio["sector"].nunique() >= 3


@pytest.mark.parametrize("profile", PROFILES)
def test_diversification_overrides_ranking(tech_dominated_metrics, profile):
    scored = score_stocks(tech_dominated_metrics, profile)
    plain_top_four = scored.sort_values("score", ascending=False).index[:4]
    assert set(scored.loc[plain_top_four, "sector"]) == {"Tech"}  # the problem exists...
    portfolio = build_portfolio(tech_dominated_metrics, profile)
    assert portfolio["sector"].nunique() >= 3                     # ...and is fixed
    assert len(portfolio) == 4


def test_diversified_pick_keeps_best_stocks_first(tech_dominated_metrics):
    # Best tech stocks are kept; the lowest-ranked slots go to other sectors.
    selected = select_stocks(score_stocks(tech_dominated_metrics, "Growth"))
    assert "T1" in selected and "T2" in selected


@pytest.mark.parametrize("profile", PROFILES)
def test_weights_total_100_percent_and_are_reasonable(varied_metrics, profile):
    weights = build_portfolio(varied_metrics, profile)["weight"]
    assert weights.sum() == pytest.approx(1.0, abs=1e-12)
    assert round(weights.sum() * 10_000) == 10_000
    assert (weights >= 0.15 - 1e-9).all() and (weights <= 0.55 + 1e-9).all()


def test_weights_when_all_scores_are_zero_are_equal():
    weights = calculate_weights(pd.Series({"A": 0.0, "B": 0.0, "C": 0.0, "D": 0.0}))
    assert list(weights) == [0.25] * 4


@pytest.mark.parametrize("profile", PROFILES)
@pytest.mark.parametrize("investment", [10_000, 1_234.56, 1])
def test_dollars_equal_investment(varied_metrics, profile, investment):
    weights = build_portfolio(varied_metrics, profile)["weight"]
    assert round(dollar_allocations(investment, weights).sum() * 100) == round(investment * 100)


def test_profiles_prefer_what_they_claim(varied_metrics):
    """Conservative picks should be less volatile on average than Growth picks,
    and Growth picks should have a higher average return than Conservative picks."""
    cons = build_portfolio(varied_metrics, "Conservative")
    growth = build_portfolio(varied_metrics, "Growth")
    assert cons["volatility"].mean() < growth["volatility"].mean()
    assert growth["historical_return"].mean() > cons["historical_return"].mean()


def test_score_formula_matches_manual_calculation():
    metrics = pd.DataFrame({"norm_return": [1.0], "norm_low_vol": [0.5]}, index=["A"])
    assert STRATEGIES["Conservative"]["score_function"](metrics)["A"] == pytest.approx(0.3 * 1.0 + 0.7 * 0.5)
    assert STRATEGIES["Balanced"]["score_function"](metrics)["A"] == pytest.approx(0.5 * 1.0 + 0.5 * 0.5)
    assert STRATEGIES["Growth"]["score_function"](metrics)["A"] == pytest.approx(0.8 * 1.0 + 0.2 * 0.5)


def test_unknown_profile_raises(varied_metrics):
    with pytest.raises(ValueError):
        build_portfolio(varied_metrics, "Reckless")


def test_universe_too_small_for_rules_raises():
    metrics = make_metrics({"A": ("S1", 0.1, 0.1), "B": ("S1", 0.2, 0.2), "C": ("S2", 0.3, 0.3),
                            "D": ("S2", 0.0, 0.4)})
    with pytest.raises(ValueError):
        select_stocks(score_stocks(metrics, "Balanced"))


def test_meets_rules_detects_violations(varied_metrics):
    assert meets_rules(varied_metrics.loc[["T1", "H1", "F1", "C1"]])
    assert not meets_rules(varied_metrics.loc[["T1", "T2", "T3", "H1"]])
    assert not meets_rules(varied_metrics.loc[["T1", "H1", "F1"]])


def test_real_universe_has_enough_sectors():
    sectors = {sector for _, sector in STOCK_UNIVERSE.values()}
    assert len(sectors) >= 4
    assert 12 <= len(STOCK_UNIVERSE) <= 15


def test_compare_profiles_returns_four_stocks_each(varied_metrics):
    picks = compare_profiles(varied_metrics)
    assert set(picks) == set(PROFILES)
    assert all(len(tickers) == 4 for tickers in picks.values())


def test_results_are_reproducible(varied_metrics):
    first = build_portfolio(varied_metrics, "Balanced")
    second = build_portfolio(varied_metrics, "Balanced")
    pd.testing.assert_frame_equal(first, second)


# ---- data cleaning
def test_clean_prices_removes_duplicates_and_fills_gaps():
    # 50 trading days; 2024-01-03 appears twice; AAA has one gap (2% missing, under the 5% limit)
    dates = list(pd.date_range("2024-01-02", periods=50, freq="B"))
    dates.insert(1, dates[1])  # duplicate the 2nd date
    aaa = [10.0 + i for i in range(51)]
    bbb = [20.0 + i for i in range(51)]
    aaa[2] = 99.0        # last row for the duplicated date -> should be kept
    aaa[10] = None       # the gap
    raw = pd.DataFrame({"AAA": aaa, "BBB": bbb}, index=pd.to_datetime(dates))
    clean, log = clean_prices(raw)
    assert clean.index.is_unique and len(clean) == 50
    assert clean.loc["2024-01-03", "AAA"] == 99.0            # duplicate: last value kept
    assert clean.iloc[9]["AAA"] == clean.iloc[8]["AAA"]      # gap forward-filled
    assert not clean.isna().any().any()
    assert log


def test_clean_prices_drops_stock_with_too_much_missing_data():
    dates = pd.date_range("2024-01-01", periods=10)
    raw = pd.DataFrame({"GOOD": range(1, 11), "BAD": [None] * 6 + [5, 6, 7, 8]}, index=dates, dtype=float)
    clean, _ = clean_prices(raw)
    assert list(clean.columns) == ["GOOD"]


# ---- sector information
def test_stock_info_falls_back_when_yahoo_fails(monkeypatch, tmp_path):
    import yfinance
    import modules.data_loader as dl

    def broken(_ticker):
        raise ConnectionError("no internet")

    monkeypatch.setattr(yfinance, "Ticker", broken)
    monkeypatch.setattr(dl, "INFO_CACHE_PATH", str(tmp_path / "info.csv"))
    universe, note = dl.get_stock_info(["AAPL", "KO"])
    assert universe["AAPL"] == dl.STOCK_UNIVERSE["AAPL"]
    assert universe["KO"][1] == "Consumer Defensive"
    assert "fallback" in note


def test_stock_info_uses_yahoo_labels_when_available(monkeypatch, tmp_path):
    import yfinance
    import modules.data_loader as dl

    class FakeTicker:
        def __init__(self, ticker):
            self.info = {"longName": f"{ticker} Corp", "sector": "Test Sector"}

    monkeypatch.setattr(yfinance, "Ticker", FakeTicker)
    monkeypatch.setattr(dl, "INFO_CACHE_PATH", str(tmp_path / "info.csv"))
    universe, _ = dl.get_stock_info(["AAPL"])
    assert universe["AAPL"] == ("AAPL Corp", "Test Sector")
