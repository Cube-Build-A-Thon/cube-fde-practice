import pytest

from stock import days_of_cover, needs_reorder


def test_days_of_cover_divides_stock_by_daily_sales():
    assert days_of_cover(120, 4) == 30
    assert days_of_cover(0, 4) == 0


def test_days_of_cover_rejects_bad_input():
    with pytest.raises(ValueError):
        days_of_cover(-1, 4)
    with pytest.raises(ValueError):
        days_of_cover(10, 0)


def test_reorder_when_cover_is_shorter_than_lead_time_plus_safety():
    assert needs_reorder(100, 5, lead_time_days=14) is True    # 20 days < 14 + 7
    assert needs_reorder(110, 5, lead_time_days=14) is False   # 22 days, not < 21


def test_reorder_uses_the_safety_days_given():
    assert needs_reorder(100, 5, lead_time_days=14, safety_days=0) is False


def test_reorder_rejects_negative_days():
    with pytest.raises(ValueError):
        needs_reorder(100, 5, lead_time_days=-1)
