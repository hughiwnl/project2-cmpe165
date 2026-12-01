"""calculations.py - money and portfolio math (no Streamlit, no internet).

Weights are dicts or Series of {ticker: fraction}, where fractions add up to 1.0.
"""
import numpy as np
import pandas as pd

DECLINE_SCENARIO = 0.10  # the required "all stocks fall 10%" what-if


def allocate_units(weights, total_units):
    """Split `total_units` (a whole number) in proportion to `weights`, with NO rounding error.

    Method ("largest remainder"):
      1. Give each item the whole-number part of its exact share.
      2. A few units are left over; hand them out one at a time to the items
         whose exact share had the biggest fractional part.
    The result always adds up to exactly `total_units`.

    We use it twice: weights -> basis points (total 10,000 = 100.00%)
                     dollars -> cents       (total = investment x 100)
    """
    w = pd.Series(weights, dtype=float)
    w = w / w.sum()
    exact = w * total_units
    base = np.floor(exact + 1e-9).astype(int)
    leftover = int(total_units - base.sum())
    # mergesort is stable, so ties are broken the same way every run (reproducible)
    winners = (exact - base).sort_values(ascending=False, kind="mergesort").index[:leftover]
    base[winners] += 1
    return base


def round_weights(weights, decimals=2):
    """Round weights to 0.01% (basis points) so they still total exactly 100%."""
    units = 10 ** (decimals + 2)  # 10,000 basis points
    return allocate_units(weights, units) / units


def dollar_allocations(investment, weights):
    """Dollar amount per stock, in whole cents, adding up to exactly `investment`."""
    total_cents = int(round(investment * 100))
    return allocate_units(weights, total_cents) / 100


def portfolio_return(weights, stock_returns):
    """Weighted sum: (w1 x r1) + (w2 x r2) + ... for the stocks in the portfolio."""
    w = pd.Series(weights, dtype=float)
    r = pd.Series(stock_returns, dtype=float)
    return float((w * r[w.index]).sum())


def final_value(investment, total_return):
    """Estimated HISTORICAL final value = investment x (1 + return). Not a prediction."""
    return investment * (1 + total_return)


def equal_weights(tickers):
    """Same weight for each stock (25% each when there are four)."""
    return pd.Series(1 / len(tickers), index=list(tickers))


def compare_with_equal_weight(investment, weights, stock_returns):
    """Compare the suggested weights with equal weights for the SAME stocks."""
    suggested_return = portfolio_return(weights, stock_returns)
    equal_return = portfolio_return(equal_weights(list(weights.index)), stock_returns)
    return {
        "suggested_return": suggested_return,
        "suggested_final_value": final_value(investment, suggested_return),
        "equal_return": equal_return,
        "equal_final_value": final_value(investment, equal_return),
    }


def decline_scenario(investment, decline=DECLINE_SCENARIO):
    """Hypothetical: every stock falls by `decline` (10%). Returns loss and remaining value."""
    loss = investment * decline
    return {"estimated_loss": loss, "remaining_value": investment - loss}
