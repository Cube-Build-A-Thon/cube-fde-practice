import pytest

from tracker import (
    add_expense,
    budget_warning,
    delete_expense,
    find_expense,
    format_summary,
    format_table,
    month_totals,
    parse_amount,
    parse_category,
    parse_date,
    parse_id,
    parse_month,
    sort_expenses,
)

SAMPLE = [
    ("2026-11-28", "450.00", "Food", "Groceries"),
    ("2026-12-01", "1200.00", "Bills", "Electricity"),
    ("2026-12-05", "350.50", "Food", "Groceries"),
    ("2026-12-05", "120.00", "Transport", "Bus pass"),
    ("2026-12-12", "480.00", "Fun", "Cinema and dinner"),
]


def sample_data(budget=None):
    data = {"next_id": 1, "budget": budget, "expenses": []}
    for date, amount, category, note in SAMPLE:
        add_expense(data, date, amount, category, note)
    return data


def test_adding_five_expenses_gives_ids_one_to_five_and_keeps_values():
    data = sample_data()
    assert [e["id"] for e in data["expenses"]] == [1, 2, 3, 4, 5]
    assert data["expenses"][1] == {
        "id": 2, "date": "2026-12-01", "amount": "1200.00",
        "category": "Bills", "note": "Electricity",
    }


def test_after_deleting_id_5_the_next_expense_gets_id_6():
    data = sample_data()
    delete_expense(data, 5)
    assert add_expense(data, "2026-12-20", "10.00", "Other", "") == 6


@pytest.mark.parametrize("text", ["0", "-50", "abc", "", "10.555", "1,200", "nan", "1e5"])
def test_bad_amounts_are_refused(text):
    with pytest.raises(ValueError, match="must be a number above 0"):
        parse_amount(text)


def test_good_amount_is_shown_with_two_decimals():
    assert parse_amount("350.5") == "350.50"


@pytest.mark.parametrize("text", ["2026-02-30", "05/12/2026", "2026-2-3"])
def test_bad_dates_are_refused_and_show_the_format(text):
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        parse_date(text)


def test_bad_category_is_refused_and_shows_the_list():
    with pytest.raises(ValueError, match="Food, Transport"):
        parse_category("Fod")


def test_category_match_ignores_capitals():
    assert parse_category("food") == "Food"


def test_bad_id_is_refused():
    with pytest.raises(ValueError, match="whole number"):
        parse_id("abc")


def test_bad_month_is_refused_and_shows_the_format():
    with pytest.raises(ValueError, match="YYYY-MM"):
        parse_month("2026-13")


def test_sorting_gives_ids_five_to_one():
    data = sample_data()
    assert [e["id"] for e in sort_expenses(data)] == [5, 4, 3, 2, 1]


def test_deleting_id_4_leaves_the_others_unchanged():
    data = sample_data()
    delete_expense(data, 4)
    assert [e["id"] for e in data["expenses"]] == [1, 2, 3, 5]
    assert find_expense(data, 1)["amount"] == "450.00"


def test_looking_for_id_99_gives_none():
    assert find_expense(sample_data(), 99) is None


def test_december_totals_match_the_expected_summary():
    rows, total = month_totals(sample_data(), "2026-12")
    assert rows == [
        ("Bills", pytest.approx(1200)),
        ("Fun", pytest.approx(480)),
        ("Food", pytest.approx(350.50)),
        ("Transport", pytest.approx(120)),
    ]
    assert total == pytest.approx(2150.50)


def test_budget_warning_after_expense_five():
    data = sample_data(budget="2000.00")
    assert budget_warning(data, "2026-12") == (
        "Warning: you are 150.50 over your budget of 2000.00 for 2026-12."
    )


def test_no_budget_gives_no_warning_even_for_a_large_expense():
    data = sample_data()
    add_expense(data, "2026-12-20", "99999.00", "Other", "")
    assert budget_warning(data, "2026-12") is None


def test_spending_exactly_the_budget_gives_no_warning_but_one_cent_over_does():
    data = sample_data(budget="2150.50")
    assert budget_warning(data, "2026-12") is None
    add_expense(data, "2026-12-20", "0.01", "Other", "")
    assert budget_warning(data, "2026-12") == (
        "Warning: you are 0.01 over your budget of 2150.50 for 2026-12."
    )


def test_empty_list_and_empty_month_give_the_right_messages():
    assert format_table([]) == "No expenses yet."
    assert format_summary(sample_data(), "2026-10") == "No expenses in 2026-10."


def test_long_note_is_shortened_in_the_table_but_kept_in_full_in_the_data():
    data = sample_data()
    long_note = "x" * 200
    add_expense(data, "2026-12-20", "10.00", "Other", long_note)
    table = format_table(sort_expenses(data))
    assert "..." in table
    assert long_note not in table
    assert find_expense(data, 6)["note"] == long_note


def test_table_columns_line_up_in_every_row():
    lines = format_table(sort_expenses(sample_data())).splitlines()
    note_column = lines[0].index("Note")
    for row in lines[2:]:
        assert row[note_column - 1] == " "
        assert row[note_column] != " "
