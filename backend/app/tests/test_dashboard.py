from app.services.dashboard import STATUSES, profile_completeness


def test_all_filled_is_100_percent():
    r = profile_completeness({"state": "Jammu and Kashmir", "age_group": "18-25"})
    assert r["completeness_percent"] == 100
    assert r["missing_fields"] == []


def test_none_and_empty_values_count_as_missing():
    r = profile_completeness({"state": "J&K", "occupation": None, "interests": [], "note": ""})
    assert r["filled_fields"] == 1
    assert r["total_fields"] == 4
    assert r["completeness_percent"] == 25
    assert set(r["missing_fields"]) == {"occupation", "interests", "note"}


def test_false_and_zero_are_real_answers():
    r = profile_completeness({"is_student": False, "dependents": 0})
    assert r["completeness_percent"] == 100


def test_no_fields_does_not_divide_by_zero():
    assert profile_completeness({})["completeness_percent"] == 0


def test_statuses_match_the_database_rule():
    assert set(STATUSES) == {
        "interested", "preparing_documents", "applied", "approved", "rejected",
    }
