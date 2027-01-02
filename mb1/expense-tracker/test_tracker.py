"""Tests for the rules in tracker.py."""

import json
from decimal import Decimal

import pytest

import tracker


@pytest.fixture
def data():
    return tracker.new_data()


def test_rule_1_each_expense_gets_its_own_id(data):
    first = tracker.add_expense(data, "2026-12-29", "250", "Food", "lunch")
    second = tracker.add_expense(data, "2026-12-29", "40.50", "travel")
    assert first == {"id": 1, "date": "2026-12-29", "amount": "250", "category": "food", "note": "lunch"}
    assert second["id"] == 2


def test_a_deleted_id_is_not_used_again(data):
    tracker.add_expense(data, "2026-12-29", "1", "food")
    tracker.delete_expense(data, 1)
    assert tracker.add_expense(data, "2026-12-29", "1", "food")["id"] == 2


@pytest.mark.parametrize(
    "amount", ["0", "0.00", "-10", "abc", "", "nan", "inf", "1e5", "1,000", "1.234", "5.", "$5", "1000000000.01"]
)
def test_rule_2_bad_amounts_are_rejected(data, amount):
    with pytest.raises(ValueError, match="amount"):
        tracker.add_expense(data, "2026-12-29", amount, "food")
    assert data == tracker.new_data()


@pytest.mark.parametrize("date", ["2026-02-30", "2026-13-01", "29-12-2026", "2026-1-5", "20261229", "today", ""])
def test_rule_3_bad_dates_are_rejected_with_the_format(data, date):
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        tracker.add_expense(data, date, "10", "food")
    assert data == tracker.new_data()


def test_leap_day_is_a_real_date_only_in_a_leap_year():
    assert tracker.check_date("2028-02-29") == "2028-02-29"
    with pytest.raises(ValueError):
        tracker.check_date("2026-02-29")


def test_empty_category_is_rejected(data):
    with pytest.raises(ValueError, match="category"):
        tracker.add_expense(data, "2026-12-29", "10", "  ")


def test_rule_4_newest_date_first_then_highest_id(data):
    for date in ["2026-12-01", "2027-01-02", "2026-12-15", "2026-12-15"]:
        tracker.add_expense(data, date, "1", "food")
    assert [e["id"] for e in tracker.sort_expenses(data)] == [2, 4, 3, 1]


def test_rule_7_totals_per_category_for_one_month(data):
    for date, amount, category in [
        ("2026-12-01", "250", "food"),
        ("2026-12-31", "50", "Food"),
        ("2026-12-10", "100", "travel"),
        ("2026-11-30", "999", "food"),
        ("2025-12-10", "999", "food"),
    ]:
        tracker.add_expense(data, date, amount, category)
    assert tracker.summarise(data, "2026-12") == ({"food": 300, "travel": 100}, 400)


def test_money_is_added_exactly(data):
    tracker.add_expense(data, "2026-12-01", "0.10", "food")
    tracker.add_expense(data, "2026-12-01", "0.20", "food")
    assert tracker.summarise(data, "2026-12")[1] == Decimal("0.30")


@pytest.mark.parametrize("month", ["2026-13", "2026-1", "2026", "december"])
def test_bad_months_are_rejected(month):
    with pytest.raises(ValueError, match="YYYY-MM"):
        tracker.check_month(month)


def test_rule_8_amount_over_budget(data):
    tracker.add_expense(data, "2026-12-01", "400", "food")
    assert tracker.amount_over_budget(data, "2026-12") == 0  # no budget set
    data["budget"] = "400"
    assert tracker.amount_over_budget(data, "2026-12") == 0  # exactly the budget
    data["budget"] = "300"
    assert tracker.amount_over_budget(data, "2026-12") == 100
    assert tracker.amount_over_budget(data, "2026-11") == 0  # another month


def test_rule_9_saved_data_comes_back_the_same(data, tmp_path):
    path = tmp_path / "expenses.json"
    tracker.add_expense(data, "2026-12-29", "250.50", "food", "café, 2 people")
    data["budget"] = "5000"
    tracker.save_data(path, data)
    assert tracker.load_data(path) == data
    assert [f.name for f in tmp_path.iterdir()] == ["expenses.json"]  # no temporary file left


def test_a_missing_file_means_no_expenses(tmp_path):
    assert tracker.load_data(tmp_path / "none.json") == tracker.new_data()


GOOD = {"id": 1, "date": "2026-12-29", "amount": "5", "category": "food", "note": ""}


@pytest.mark.parametrize(
    "content",
    [
        "",
        "not json",
        "[]",
        "{}",
        "null",
        json.dumps({"next_id": 1, "budget": None, "expenses": [GOOD]}),  # next_id already used
        json.dumps({"next_id": 2, "budget": None, "expenses": [GOOD, GOOD]}),  # same ID twice
        json.dumps({"next_id": 2, "budget": "abc", "expenses": [GOOD]}),
        json.dumps({"next_id": 2, "budget": None, "expenses": [{**GOOD, "amount": "-5"}]}),
        json.dumps({"next_id": 2, "budget": None, "expenses": [{**GOOD, "date": 5}]}),
    ],
)
def test_a_damaged_file_is_reported_and_left_alone(tmp_path, content):
    path = tmp_path / "expenses.json"
    path.write_text(content)
    with pytest.raises(ValueError, match="damaged"):
        tracker.load_data(path)
    assert path.read_text() == content
