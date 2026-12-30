from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from app.eligibility_engine.rules import (
    ELIGIBLE,
    NOT_ELIGIBLE,
    UNCLEAR,
    RuleResult,
    check_requirement,
    overall_result,
)

TODAY = date(2026, 12, 26)


def requirement(category, **values):
    defaults = dict(
        category=category,
        description="",
        source_quote="",
        is_mandatory=True,
        quote_verified=True,
        amount_rupees=None,
        years=None,
        certificate_name=None,
    )
    return SimpleNamespace(**(defaults | values))


def profile(**values):
    defaults = dict(
        started_on=date(2020, 4, 1),
        gstin=None,
        udyam_number=None,
        turnovers=[
            SimpleNamespace(year_start=2025, amount=Decimal("7000000")),
            SimpleNamespace(year_start=2024, amount=Decimal("6000000")),
            SimpleNamespace(year_start=2023, amount=Decimal("5000000")),
        ],
        certifications=[SimpleNamespace(name="ISO 9001", valid_until=date(2027, 12, 31))],
        projects=[
            SimpleNamespace(
                title="School building", value=Decimal("4500000"), completed_on=date(2024, 3, 15)
            )
        ],
    )
    return SimpleNamespace(**(defaults | values))


def check(req, prof=None):
    return check_requirement(req, prof or profile(), TODAY).result


# Turnover: average of last 3 years is Rs 60 lakh
def test_turnover_meets_requirement():
    assert check(requirement("turnover", amount_rupees=5000000, years=3)) == ELIGIBLE


def test_turnover_below_requirement():
    assert check(requirement("turnover", amount_rupees=8000000, years=3)) == NOT_ELIGIBLE


def test_missing_turnover_year_is_unclear():
    only_two_years = profile(turnovers=profile().turnovers[:2])
    assert check(requirement("turnover", amount_rupees=5000000, years=3), only_two_years) == UNCLEAR


# Experience: business started April 2020, so 6 full years by December 2026
def test_enough_experience():
    assert check(requirement("experience", years=5)) == ELIGIBLE


def test_not_enough_experience():
    assert check(requirement("experience", years=10)) == NOT_ELIGIBLE


def test_missing_start_date_is_unclear():
    assert check(requirement("experience", years=5), profile(started_on=None)) == UNCLEAR


# Similar work: one project worth Rs 45 lakh, completed March 2024
def test_recent_big_project_needs_user_to_confirm_it_is_similar():
    # value and date pass, but only the user can say the work is "similar"
    result = check_requirement(
        requirement("similar_work", amount_rupees=4000000, years=7), profile(), TODAY
    )
    assert result.result == UNCLEAR
    assert "meets the value and time limit" in result.explanation


def test_small_projects_do_not_meet_similar_work():
    assert check(requirement("similar_work", amount_rupees=9000000, years=7)) == NOT_ELIGIBLE


def test_old_project_does_not_count():
    assert check(requirement("similar_work", amount_rupees=4000000, years=1)) == NOT_ELIGIBLE


# Certificates
def test_matching_certificate():
    assert check(requirement("certification", certificate_name="ISO 9001:2015")) == ELIGIBLE


def test_expired_certificate():
    expired = profile(certifications=[SimpleNamespace(name="ISO 9001", valid_until=date(2025, 1, 1))])
    assert check(requirement("certification", certificate_name="ISO 9001:2015"), expired) == NOT_ELIGIBLE


def test_certificate_not_in_profile_is_unclear():
    assert check(requirement("certification", certificate_name="ISO 14001")) == UNCLEAR


# Registration and other conditions
def test_gst_registration_without_gstin_is_unclear():
    assert check(requirement("registration", description="Valid GST registration")) == UNCLEAR


def test_gst_registration_with_gstin():
    with_gstin = profile(gstin="27ABCDE1234F1Z5")
    assert check(requirement("registration", description="Valid GST registration"), with_gstin) == ELIGIBLE


def test_other_conditions_need_a_person():
    assert check(requirement("other", description="Not blacklisted")) == UNCLEAR


def test_unverified_quote_is_unclear_even_if_numbers_pass():
    req = requirement("turnover", amount_rupees=5000000, years=3, quote_verified=False)
    assert check(req) == UNCLEAR


# Overall result
def pair(result, mandatory=True):
    return (SimpleNamespace(is_mandatory=mandatory), RuleResult(result, ""))


def test_overall_eligible_only_when_every_mandatory_rule_passes():
    assert overall_result([pair(ELIGIBLE), pair(ELIGIBLE)]) == ELIGIBLE


def test_one_failed_mandatory_rule_means_not_eligible():
    assert overall_result([pair(ELIGIBLE), pair(NOT_ELIGIBLE), pair(UNCLEAR)]) == NOT_ELIGIBLE


def test_unclear_mandatory_rule_means_unclear():
    assert overall_result([pair(ELIGIBLE), pair(UNCLEAR)]) == UNCLEAR


def test_optional_rule_does_not_change_the_result():
    assert overall_result([pair(ELIGIBLE), pair(NOT_ELIGIBLE, mandatory=False)]) == ELIGIBLE


def test_no_requirements_is_unclear():
    assert overall_result([]) == UNCLEAR


def test_short_certificate_name_does_not_match_everything():
    # a tender that only says "ISO" must not count any ISO certificate as a match
    assert check(requirement("certification", certificate_name="ISO")) == UNCLEAR


def test_start_date_in_the_future_is_unclear():
    future_start = profile(started_on=date(2030, 1, 1))
    assert check(requirement("experience", years=3), future_start) == UNCLEAR
