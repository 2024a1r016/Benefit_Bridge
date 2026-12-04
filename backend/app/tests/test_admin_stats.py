from app.services.admin_stats import zero_fill
from app.services.dashboard import STATUSES


def test_zero_fill_includes_missing_keys_as_zero():
    result = zero_fill([("applied", 2)], STATUSES)
    assert result["applied"] == 2
    assert result["rejected"] == 0
    assert set(result) == set(STATUSES)


def test_zero_fill_with_no_rows_is_all_zero():
    assert set(zero_fill([], STATUSES).values()) == {0}


def test_zero_fill_keeps_unexpected_keys_instead_of_hiding_them():
    result = zero_fill([("surprise", 3)], STATUSES)
    assert result["surprise"] == 3
