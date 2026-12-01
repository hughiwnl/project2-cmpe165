"""validation.py - checks the user's input before anything else runs.

Each function returns a pair: (clean_value, error_message).
  * If the input is fine:   (value, None)
  * If the input is bad:    (None, "human-readable message")
The UI just shows the message, so nothing ever crashes on bad input.
"""
import math

MAX_INVESTMENT = 1_000_000_000  # sanity limit: one billion dollars
VALID_PROFILES = ("Conservative", "Balanced", "Growth")


def validate_investment_amount(raw_value):
    """Turn what the user typed into a positive dollar amount (rounded to cents)."""
    if raw_value is None:
        return None, "Please enter an investment amount."

    # Accept numbers directly; for text, remove spaces, '$' and thousands commas.
    if isinstance(raw_value, str):
        text = raw_value.strip().replace("$", "").replace(",", "")
        if text == "":
            return None, "Please enter an investment amount (it cannot be blank)."
    else:
        text = raw_value

    try:
        amount = float(text)
    except (TypeError, ValueError):
        return None, "The investment amount must be a number, for example 10000."

    if not math.isfinite(amount):  # rejects 'nan' and 'inf'
        return None, "The investment amount must be a real number."
    if amount == 0:
        return None, "The investment amount cannot be zero."
    if amount < 0:
        return None, "The investment amount cannot be negative."
    if amount > MAX_INVESTMENT:
        return None, f"The investment amount cannot exceed ${MAX_INVESTMENT:,}."

    return round(amount, 2), None


def validate_risk_profile(profile):
    """Make sure the risk profile is one of the three supported options."""
    if profile in VALID_PROFILES:
        return profile, None
    return None, "Please choose Conservative, Balanced, or Growth."
