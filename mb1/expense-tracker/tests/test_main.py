import os

import pytest

import main
from storage import load_data, save_data
from tracker import add_expense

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


def type_answers(monkeypatch, answers):
    """Make input() return the answers one by one, as if typed."""
    remaining = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(remaining))


def test_wrong_amount_then_right_one_shows_the_error_and_saves_one_expense(
    tmp_path, monkeypatch, capsys
):
    path = tmp_path / "expenses.json"
    type_answers(monkeypatch, ["2026-12-20", "0", "10", "Food", ""])
    data = main.add_menu(path, {"next_id": 1, "budget": None, "expenses": []})
    assert "must be a number above 0" in capsys.readouterr().out
    assert len(data["expenses"]) == 1
    assert len(load_data(path)["expenses"]) == 1


def test_impossible_date_then_real_one_is_saved(tmp_path, monkeypatch, capsys):
    path = tmp_path / "expenses.json"
    type_answers(monkeypatch, ["2026-02-30", "2026-12-20", "10", "Food", ""])
    data = main.add_menu(path, {"next_id": 1, "budget": None, "expenses": []})
    assert "is not a real date" in capsys.readouterr().out
    assert data["expenses"][0]["date"] == "2026-12-20"


def test_going_over_budget_shows_the_warning_and_still_saves(
    tmp_path, monkeypatch, capsys
):
    path = tmp_path / "expenses.json"
    data = sample_data(budget="2000.00")
    data["expenses"].pop()  # start with expenses 1 to 4 only
    data["next_id"] = 5
    type_answers(monkeypatch, ["2026-12-12", "480", "Fun", "Cinema and dinner"])
    data = main.add_menu(path, data)
    assert "150.50 over your budget of 2000.00" in capsys.readouterr().out
    assert len(load_data(path)["expenses"]) == 5


@pytest.mark.parametrize(
    "answer, removed",
    [("y", True), ("yes", True), ("n", False), ("", False)],
)
def test_delete_only_removes_on_yes(tmp_path, monkeypatch, answer, removed):
    path = tmp_path / "expenses.json"
    data = sample_data()
    type_answers(monkeypatch, ["4", answer])
    data = main.delete_menu(path, data)
    ids = [e["id"] for e in data["expenses"]]
    assert (4 not in ids) is removed


def test_deleting_id_99_says_it_was_not_found(tmp_path, monkeypatch, capsys):
    path = tmp_path / "expenses.json"
    data = sample_data()
    type_answers(monkeypatch, ["99"])
    data = main.delete_menu(path, data)
    assert "Expense 99 was not found." in capsys.readouterr().out
    assert len(data["expenses"]) == 5


def test_bad_budgets_show_errors_and_the_good_one_is_kept(tmp_path, monkeypatch, capsys):
    path = tmp_path / "expenses.json"
    type_answers(monkeypatch, ["0", "-1", "abc", "2000"])
    data = main.budget_menu(path, {"next_id": 1, "budget": None, "expenses": []})
    assert capsys.readouterr().out.count("must be a number above 0") == 3
    assert data["budget"] == "2000.00"
    assert load_data(path)["budget"] == "2000.00"


def test_failed_save_shows_an_error_and_keeps_the_old_data(tmp_path, monkeypatch, capsys):
    path = tmp_path / "expenses.json"
    data = sample_data()
    save_data(path, data)
    os.mkdir(str(path) + ".tmp")  # makes the next save fail
    type_answers(monkeypatch, ["2026-12-20", "10", "Food", ""])
    result = main.add_menu(path, data)
    assert "was not saved" in capsys.readouterr().out
    assert len(result["expenses"]) == 5
    assert len(load_data(path)["expenses"]) == 5


def test_damaged_file_shows_a_message_and_stops(tmp_path, capsys):
    path = tmp_path / "expenses.json"
    path.write_text("abc", encoding="utf-8")
    main.main(path)
    assert "damaged" in capsys.readouterr().out
    assert path.read_text(encoding="utf-8") == "abc"


def test_ctrl_c_closes_politely_and_does_not_save_the_unfinished_expense(
    tmp_path, monkeypatch, capsys
):
    path = tmp_path / "expenses.json"
    save_data(path, sample_data())
    answers = iter(["1", "2026-12-20", "10"])

    def fake_input(prompt=""):
        try:
            return next(answers)
        except StopIteration:
            raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", fake_input)
    main.main(path)
    assert "Closed" in capsys.readouterr().out
    assert len(load_data(path)["expenses"]) == 5
