from datetime import date

from app.services.eligibility import (
    APPEARS_ELIGIBLE, CANNOT_DETERMINE, LIKELY_INELIGIBLE, NEEDS_MORE_INFO,
    calculate_age, evaluate_scheme,
)

TODAY = date(2026, 10, 20)


def rule(field, operator, value, mandatory=True):
    return {"field": field, "operator": operator, "value": value,
            "description": f"{field} {operator} {value}", "is_mandatory": mandatory}


def scheme(rules, status="verified", states=None):
    return {"rules": rules, "verification_status": status, "applicable_states": states or []}


# ---- age boundaries -------------------------------------------------------
def test_age_calculation_before_and_on_birthday():
    assert calculate_age(date(1966, 10, 21), TODAY) == 59  # birthday tomorrow
    assert calculate_age(date(1966, 10, 20), TODAY) == 60  # birthday today


def test_age_59_is_ineligible_for_age_gte_60():
    s = scheme([rule("age", "gte", 60)])
    r = evaluate_scheme(s, {"date_of_birth": date(1966, 10, 21)}, TODAY)
    assert r.status == LIKELY_INELIGIBLE


def test_age_60_is_eligible_for_age_gte_60():
    s = scheme([rule("age", "gte", 60)])
    r = evaluate_scheme(s, {"date_of_birth": date(1966, 10, 20)}, TODAY)
    assert r.status == APPEARS_ELIGIBLE


def test_age_upper_limit_is_inclusive():
    s = scheme([rule("age", "lte", 40)])
    assert evaluate_scheme(s, {"date_of_birth": date(1986, 10, 20)}, TODAY).status == APPEARS_ELIGIBLE  # 40
    assert evaluate_scheme(s, {"date_of_birth": date(1985, 10, 20)}, TODAY).status == LIKELY_INELIGIBLE  # 41


# ---- unknown is never satisfied, never ineligible --------------------------
def test_missing_dob_needs_more_info_not_ineligible():
    s = scheme([rule("age", "gte", 60)])
    r = evaluate_scheme(s, {}, TODAY)
    assert r.status == NEEDS_MORE_INFO
    assert r.missing_info


def test_prefer_not_to_say_counts_as_missing():
    s = scheme([rule("social_category", "in", ["sc", "st"])])
    r = evaluate_scheme(s, {"social_category": "prefer_not_to_say"}, TODAY)
    assert r.status == NEEDS_MORE_INFO


def test_known_failure_beats_unknown():
    s = scheme([rule("age", "gte", 60), rule("occupation_status", "in", ["farmer"])])
    r = evaluate_scheme(s, {"date_of_birth": date(2000, 1, 1)}, TODAY)  # age 26, occupation unknown
    assert r.status == LIKELY_INELIGIBLE


def test_optional_rule_does_not_block():
    s = scheme([rule("age", "gte", 18), rule("is_student", "eq", True, mandatory=False)])
    r = evaluate_scheme(s, {"date_of_birth": date(2000, 1, 1)}, TODAY)
    assert r.status == APPEARS_ELIGIBLE


# ---- honesty rules --------------------------------------------------------
def test_scheme_without_rules_cannot_be_determined():
    r = evaluate_scheme(scheme([]), {"date_of_birth": date(2000, 1, 1)}, TODAY)
    assert r.status == CANNOT_DETERMINE


def test_unverified_scheme_is_never_appears_eligible():
    s = scheme([rule("age", "gte", 18)], status="unverified")
    r = evaluate_scheme(s, {"date_of_birth": date(2000, 1, 1)}, TODAY)
    assert r.status == CANNOT_DETERMINE


def test_sample_scheme_is_never_appears_eligible():
    s = scheme([rule("age", "gte", 18)], status="sample")
    r = evaluate_scheme(s, {"date_of_birth": date(2000, 1, 1)}, TODAY)
    assert r.status == CANNOT_DETERMINE


def test_disclaimer_always_present():
    r = evaluate_scheme(scheme([]), {}, TODAY)
    assert "not an official government eligibility decision" in r.disclaimer


# ---- other fields ---------------------------------------------------------
def test_student_and_occupation_rules():
    s = scheme([rule("is_student", "eq", True)])
    assert evaluate_scheme(s, {"is_student": True}, TODAY).status == APPEARS_ELIGIBLE
    assert evaluate_scheme(s, {"is_student": False}, TODAY).status == LIKELY_INELIGIBLE
    assert evaluate_scheme(s, {}, TODAY).status == NEEDS_MORE_INFO


def test_state_restriction():
    s = scheme([], states=["Jammu and Kashmir"])
    assert evaluate_scheme(s, {"state": "jammu and kashmir"}, TODAY).status == APPEARS_ELIGIBLE
    assert evaluate_scheme(s, {"state": "Kerala"}, TODAY).status == LIKELY_INELIGIBLE
    assert evaluate_scheme(s, {}, TODAY).status == NEEDS_MORE_INFO


def test_income_band_fully_below_limit_is_met():
    s = scheme([rule("income", "lte", 250_000)])
    assert evaluate_scheme(s, {"income_range": "1_to_2_5_lakh"}, TODAY).status == APPEARS_ELIGIBLE


def test_income_band_straddling_limit_is_unknown():
    s = scheme([rule("income", "lte", 300_000)])
    r = evaluate_scheme(s, {"income_range": "2_5_to_5_lakh"}, TODAY)  # 2.5-5 lakh straddles 3 lakh
    assert r.status == NEEDS_MORE_INFO


def test_income_band_fully_above_limit_is_not_met():
    s = scheme([rule("income", "lte", 250_000)])
    assert evaluate_scheme(s, {"income_range": "5_to_8_lakh"}, TODAY).status == LIKELY_INELIGIBLE


def test_education_minimum():
    s = scheme([rule("education_level", "gte", "12th_pass")])
    assert evaluate_scheme(s, {"education_level": "undergraduate"}, TODAY).status == APPEARS_ELIGIBLE
    assert evaluate_scheme(s, {"education_level": "10th_pass"}, TODAY).status == LIKELY_INELIGIBLE


def test_list_field_circumstances():
    s = scheme([rule("household_circumstances", "in", ["widow", "orphan"])])
    assert evaluate_scheme(s, {"household_circumstances": ["widow"]}, TODAY).status == APPEARS_ELIGIBLE
    assert evaluate_scheme(s, {"household_circumstances": ["migrant_worker"]}, TODAY).status == LIKELY_INELIGIBLE
    assert evaluate_scheme(s, {"household_circumstances": []}, TODAY).status == NEEDS_MORE_INFO
