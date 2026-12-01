import pytest

from modules.validation import validate_investment_amount, validate_risk_profile


@pytest.mark.parametrize("text, expected", [
    ("10000", 10000.0), ("$10,000", 10000.0), ("  250.50 ", 250.5), ("0.01", 0.01), (500, 500.0),
])
def test_positive_amounts_are_accepted(text, expected):
    amount, error = validate_investment_amount(text)
    assert error is None
    assert amount == expected


@pytest.mark.parametrize("bad, message_part", [
    ("", "blank"), ("   ", "blank"), (None, "enter"),
    ("abc", "number"), ("12abc", "number"), ("nan", "real number"), ("inf", "real number"),
    ("0", "zero"), ("0.00", "zero"),
    ("-5", "negative"), ("-10000", "negative"),
])
def test_bad_amounts_are_rejected_with_a_message(bad, message_part):
    amount, error = validate_investment_amount(bad)
    assert amount is None
    assert message_part in error.lower()


def test_absurdly_large_amount_is_rejected():
    amount, error = validate_investment_amount("1e12")
    assert amount is None and error is not None


@pytest.mark.parametrize("profile", ["Conservative", "Balanced", "Growth"])
def test_valid_risk_profiles(profile):
    assert validate_risk_profile(profile) == (profile, None)


@pytest.mark.parametrize("profile", ["", None, "Aggressive", "growth"])
def test_invalid_risk_profiles(profile):
    value, error = validate_risk_profile(profile)
    assert value is None and error is not None
