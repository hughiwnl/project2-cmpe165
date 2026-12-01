"""portfolio_strategy.py - the three risk-profile strategies, stock selection and weights.

STRATEGY PATTERN (lightweight version)
  Each risk profile is its own scoring function (conservative_score, balanced_score,
  growth_score). They all take the same input and return the same kind of output, so the
  rest of the program can pick one from the STRATEGIES dictionary without any if/else
  chains. Adding a new profile means adding one function and one dictionary entry.

Everything here is deterministic: the same metrics always give the same portfolio.
"""
import pandas as pd

from modules.calculations import round_weights

PORTFOLIO_SIZE = 4
MIN_SECTORS = 3
# Each weight = 60% "equal share" + 40% "score share". That mathematically keeps every
# weight between 0.6*25% = 15% and 15% + 40% = 55% (no tiny or huge positions).
EQUAL_SHARE_BLEND = 0.6
SCORE_GAP_BONUS = 0.05


# ---------------------------------------------------------------- scoring strategies
def weighted_score(metrics, return_weight, low_vol_weight):
    """score = return_weight x normalized return + low_vol_weight x normalized low-volatility."""
    return return_weight * metrics["norm_return"] + low_vol_weight * metrics["norm_low_vol"]


def conservative_score(metrics):
    return weighted_score(metrics, 0.30, 0.70)


def balanced_score(metrics):
    return weighted_score(metrics, 0.50, 0.50)


def growth_score(metrics):
    return weighted_score(metrics, 0.80, 0.20)


STRATEGIES = {
    "Conservative": {
        "score_function": conservative_score,
        "formula": "30% normalized return + 70% normalized low-volatility score",
        "description": "Prefers steadier stocks (lower volatility). Return still matters a little.",
    },
    "Balanced": {
        "score_function": balanced_score,
        "formula": "50% normalized return + 50% normalized low-volatility score",
        "description": "Weighs historical return and low volatility equally.",
    },
    "Growth": {
        "score_function": growth_score,
        "formula": "80% normalized return + 20% normalized low-volatility score",
        "description": "Prefers high historical return and tolerates larger price swings.",
    },
}


def score_stocks(metrics, profile):
    """Return a copy of `metrics` with a 'score' column for the chosen profile."""
    if profile not in STRATEGIES:
        raise ValueError(f"Unknown risk profile: {profile!r}")
    scored = metrics.copy()
    scored["score"] = STRATEGIES[profile]["score_function"](metrics)
    return scored


# ---------------------------------------------------------------- selection
def rank_stocks(scored):
    """Sort best score first. Ties are broken alphabetically so results are reproducible."""
    ranked = scored.assign(_ticker=scored.index)
    ranked = ranked.sort_values(["score", "_ticker"], ascending=[False, True])
    return ranked.drop(columns="_ticker")


def select_stocks(scored, portfolio_size=PORTFOLIO_SIZE, min_sectors=MIN_SECTORS):
    """Pick `portfolio_size` stocks covering at least `min_sectors` sectors.

    Greedy algorithm:
      Go down the ranked list (best score first). Accept a stock UNLESS accepting it would
      make the sector rule impossible. The rule is impossible when
          (sectors we still need)  >  (slots still open after this pick).
      Usually this just takes the top 4. If the top 4 are crowded into too few sectors,
      the algorithm skips the lower-ranked same-sector stocks and takes the best stock from
      a new sector instead.
    """
    ranked = rank_stocks(scored)
    if len(ranked) < portfolio_size or ranked["sector"].nunique() < min_sectors:
        raise ValueError("The stock universe is too small to satisfy the portfolio rules.")

    selected, sectors_chosen = [], set()
    for ticker, row in ranked.iterrows():
        if len(selected) == portfolio_size:
            break
        sectors_if_picked = sectors_chosen | {row["sector"]}
        slots_left_after = portfolio_size - (len(selected) + 1)
        sectors_still_needed = max(0, min_sectors - len(sectors_if_picked))
        if sectors_still_needed <= slots_left_after:
            selected.append(ticker)
            sectors_chosen = sectors_if_picked

    if not meets_rules(scored.loc[selected], portfolio_size, min_sectors):
        raise RuntimeError("Selection failed the diversification rules.")  # safety net
    return selected


def meets_rules(portfolio, portfolio_size=PORTFOLIO_SIZE, min_sectors=MIN_SECTORS):
    """True if the portfolio has exactly the right number of stocks and enough sectors."""
    return len(portfolio) == portfolio_size and portfolio["sector"].nunique() >= min_sectors


# ---------------------------------------------------------------- weights
def calculate_weights(selected_scores):
    """Turn the four scores into weights that add up to exactly 100%.

    1. Measure each score above the weakest selected stock, plus a small bonus (0.05) so
       the weakest stock still gets a share:   gap = score - lowest score + 0.05
    2. score share  = gap / sum of gaps            (higher score -> bigger share)
    3. raw weight   = 0.6 x equal share + 0.4 x score share
    4. Round to 0.01% with the largest-remainder method so the total is exactly 100%.
    If all four scores are equal, every stock gets exactly 25%.
    """
    equal_share = 1 / len(selected_scores)
    gaps = selected_scores - selected_scores.min() + SCORE_GAP_BONUS
    score_share = gaps / gaps.sum()
    raw = EQUAL_SHARE_BLEND * equal_share + (1 - EQUAL_SHARE_BLEND) * score_share
    return round_weights(raw)


# ---------------------------------------------------------------- full portfolio
def build_reason(ticker, row, rank, universe_size, profile, in_plain_top_four):
    """A short plain-English explanation of why this stock was chosen."""
    text = (f"Ranked #{rank} of {universe_size} under the {profile} strategy "
            f"(score {row['score']:.2f}); return {row['historical_return']:+.1%}, "
            f"volatility {row['volatility']:.1%}.")
    if not in_plain_top_four:
        text += (f" It is not in the overall top 4, but it was chosen to add the "
                 f"{row['sector']} sector so the portfolio covers at least {MIN_SECTORS} sectors.")
    return text


def build_portfolio(metrics, profile):
    """Full pipeline: score -> select 4 stocks -> weights -> explanations.

    Returns a DataFrame (one row per selected stock) with columns:
    company, sector, historical_return, volatility, score, rank, weight, reason
    """
    scored = score_stocks(metrics, profile)
    ranked = rank_stocks(scored)
    rank_of = {ticker: position + 1 for position, ticker in enumerate(ranked.index)}
    plain_top_four = set(ranked.index[:PORTFOLIO_SIZE])

    selected = select_stocks(scored)
    portfolio = scored.loc[selected,
                           ["company", "sector", "historical_return", "volatility", "score"]].copy()
    portfolio["rank"] = [rank_of[t] for t in portfolio.index]
    portfolio["weight"] = calculate_weights(portfolio["score"])
    portfolio["reason"] = [
        build_reason(t, portfolio.loc[t], rank_of[t], len(scored), profile, t in plain_top_four)
        for t in portfolio.index
    ]
    return portfolio.sort_values("weight", ascending=False)


def compare_profiles(metrics):
    """Which four tickers each profile would pick (used to show how the profile mattered)."""
    return {name: list(build_portfolio(metrics, name).index) for name in STRATEGIES}
