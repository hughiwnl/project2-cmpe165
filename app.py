"""app.py - the Streamlit user interface.

This file only collects input and displays results. All the real work happens in modules/:
  validation -> data_loader -> stock_analysis -> portfolio_strategy -> calculations
"""
import pandas as pd
import streamlit as st

from modules.calculations import (compare_with_equal_weight, decline_scenario,
                                  dollar_allocations, final_value, portfolio_return)
from modules.data_loader import DataLoadError, HISTORY_PERIOD, get_price_data, get_stock_info
from modules.portfolio_strategy import STRATEGIES, build_portfolio, compare_profiles
from modules.stock_analysis import build_metrics_table
from modules.validation import validate_investment_amount, validate_risk_profile

DISCLAIMER = ("**Educational use only.** This tool is a university project. It is not financial "
              "advice, it does not place trades, and past performance does not guarantee "
              "future results.")


@st.cache_data(ttl=300, show_spinner="Loading historical prices...")  # refresh every 5 min
def load_metrics():
    """Download + clean prices and compute metrics once; Streamlit remembers the result."""
    prices, cleaning_log, source = get_price_data()
    universe, sector_note = get_stock_info(list(prices.columns))
    metrics = build_metrics_table(prices, universe)
    cleaning_log = cleaning_log + [sector_note + "."]
    period = f"{prices.index[0].date()} to {prices.index[-1].date()}"
    return metrics, cleaning_log, source, period


def money(value):
    return f"${value:,.2f}"


def show_portfolio_table(portfolio, dollars):
    table = pd.DataFrame({
        "Ticker": portfolio.index,
        "Company": portfolio["company"].values,
        "Sector": portfolio["sector"].values,
        "Historical return": [f"{r:+.2%}" for r in portfolio["historical_return"]],
        "Volatility (annual)": [f"{v:.2%}" for v in portfolio["volatility"]],
        "Score": [f"{s:.3f}" for s in portfolio["score"]],
        "Allocation %": [f"{w:.2%}" for w in portfolio["weight"]],
        "Dollar allocation": [money(d) for d in dollars],
    })
    st.dataframe(table, hide_index=True)


def main():
    st.set_page_config(page_title="Stock Portfolio Suggestion Engine", page_icon="📈")
    st.title("Stock Portfolio Suggestion Engine")
    st.info(DISCLAIMER)

    # ---------------- Input section
    st.header("Your inputs")
    amount_text = st.text_input("Investment amount (USD)", value="10000")
    profile = st.selectbox("Risk profile", list(STRATEGIES))

    if not st.button("Generate Portfolio", type="primary"):
        return

    amount, amount_error = validate_investment_amount(amount_text)
    profile, profile_error = validate_risk_profile(profile)
    if amount_error or profile_error:
        st.error(amount_error or profile_error)
        return

    try:
        metrics, cleaning_log, source, period = load_metrics()
    except DataLoadError as error:
        st.error(f"Could not load market data: {error}")
        return

    portfolio = build_portfolio(metrics, profile)
    dollars = dollar_allocations(amount, portfolio["weight"])
    stock_returns = portfolio["historical_return"]
    total_return = portfolio_return(portfolio["weight"], stock_returns)
    comparison = compare_with_equal_weight(amount, portfolio["weight"], stock_returns)
    scenario = decline_scenario(amount)

    # 1. Risk profile explanation
    st.header(f"1. {profile} profile")
    st.write(STRATEGIES[profile]["description"])
    st.write(f"**Scoring formula:** {STRATEGIES[profile]['formula']}")
    st.caption("Return and volatility are each rescaled to 0-1 across the stock universe "
               "(min-max normalization) so they can be combined fairly.")
    picks = compare_profiles(metrics)
    st.write("**How the profile changed the result:** each profile ranks the same stocks "
             "differently, so it picks a different four:")
    st.table(pd.DataFrame({"Profile": list(picks), "Selected stocks": [", ".join(t) for t in picks.values()]}))

    # Stock analysis for the whole universe
    st.header("Stock analysis (all stocks)")
    everything = metrics.sort_values("historical_return", ascending=False)
    st.dataframe(pd.DataFrame({
        "Ticker": everything.index,
        "Company": everything["company"].values,
        "Sector": everything["sector"].values,
        "Historical return": [f"{r:+.2%}" for r in everything["historical_return"]],
        "Volatility (annual)": [f"{v:.2%}" for v in everything["volatility"]],
    }), hide_index=True)
    st.caption(f"Historical return = (final - initial adjusted close) / initial adjusted close, over {period}.")

    # 2-4. Portfolio, reasons, allocation
    st.header("2. Suggested portfolio")
    show_portfolio_table(portfolio, dollars)
    st.bar_chart(pd.Series(dollars.values, index=portfolio.index, name="Dollar allocation"))
    st.caption(f"Sectors covered: {portfolio['sector'].nunique()} "
               f"({', '.join(sorted(portfolio['sector'].unique()))}). "
               f"Total allocated: {money(dollars.sum())}.")

    st.header("3. Why each stock was selected")
    for ticker, row in portfolio.iterrows():
        st.markdown(f"**{ticker} - {row['company']}** ({row['sector']}): {row['reason']}")

    # 5-6. Portfolio return
    st.header("4. Historical portfolio return")
    col1, col2 = st.columns(2)
    col1.metric("Portfolio historical return", f"{total_return:+.2%}")
    col2.metric("Estimated historical final value", money(final_value(amount, total_return)))
    st.caption("Portfolio return = sum of (weight x stock historical return). This is a "
               "historical educational calculation, NOT a prediction of future results.")

    # 7. Equal-weight comparison
    st.header("5. Comparison with an equal-weight portfolio (same 4 stocks, 25% each)")
    st.table(pd.DataFrame({
        "Portfolio": ["Suggested", "Equal-weight"],
        "Historical return": [f"{comparison['suggested_return']:+.2%}", f"{comparison['equal_return']:+.2%}"],
        "Historical final value": [money(comparison["suggested_final_value"]), money(comparison["equal_final_value"])],
    }))
    st.caption("Historical performance does not guarantee future results.")

    # 8. Decline scenario
    st.header("6. What happens if all selected stocks decline by 10%?")
    col1, col2 = st.columns(2)
    col1.metric("Estimated loss", money(scenario["estimated_loss"]))
    col2.metric("Remaining portfolio value", money(scenario["remaining_value"]))
    st.caption("Hypothetical scenario only: loss = investment x 10%.")

    # 9. Limitations + data notes
    st.header("7. Limitations")
    st.markdown(
        "- Historical returns do not predict future returns.\n"
        f"- About one year ({HISTORY_PERIOD}) is a short history, and the stock universe is intentionally small.\n"
        "- Historical volatility is an imperfect measure of future risk.\n"
        "- The scoring weights are human-designed assumptions.\n"
        "- Sector diversification does not eliminate investment risk.\n"
        "- Market data may contain errors, gaps or API limitations.\n"
        "- This application is educational and is not financial advice."
    )
    with st.expander("Data details"):
        st.write(f"**Source:** {source}")
        st.write(f"**Period used:** {period} (adjusted closing prices)")
        for message in cleaning_log:
            st.write(f"- {message}")


main()
