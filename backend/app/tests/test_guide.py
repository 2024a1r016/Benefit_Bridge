from datetime import date

from app.api.v1.guide import answers_to_profile
from app.schemas.guide import GuideAnswers
from app.services.eligibility import calculate_age


def test_age_round_trips_through_date_of_birth():
    today = date(2026, 10, 27)
    for age in (0, 18, 35, 60, 100):
        profile = answers_to_profile(GuideAnswers(age=age), today)
        assert calculate_age(profile["date_of_birth"], today) == age


def test_skipped_answers_stay_unknown():
    profile = answers_to_profile(GuideAnswers())
    assert profile["date_of_birth"] is None
    assert profile["state"] is None
    assert profile["income_range"] is None
    assert profile["occupation_status"] is None
    assert profile["has_disability"] is None
    assert profile["is_student"] is None


def test_student_sets_is_student_only_for_students():
    assert answers_to_profile(GuideAnswers(occupation_status="student"))["is_student"] is True
    assert answers_to_profile(GuideAnswers(occupation_status="farmer"))["is_student"] is None


def test_blank_state_is_treated_as_skipped():
    assert answers_to_profile(GuideAnswers(state="   "))["state"] is None
