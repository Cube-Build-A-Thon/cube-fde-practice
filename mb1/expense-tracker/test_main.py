"""Tests for main.py: each one types commands into the program, as a user would."""

import pytest

import main
import tracker


@pytest.fixture
def run(tmp_path, monkeypatch, capsys):
    """Start the program, type the lines, close it, and return what it printed."""

    def run_program(*lines):
        answers = iter(lines)

        def fake_input(prompt):
            try:
                return next(answers)
            except StopIteration:
                raise EOFError from None

        monkeypatch.setattr("builtins.input", fake_input)
        main.main(tmp_path / "expenses.json")
        return capsys.readouterr().out

    return run_program


def test_rules_1_and_9_expenses_are_there_after_reopening(run):
    assert "Saved with ID 1." in run('add 2026-12-29 250 food "lunch with team"', "quit")
    output = run("list")
    assert "2026-12-29  250.00  food      lunch with team" in output


def test_rules_2_and_3_bad_input_saves_nothing(run):
    output = run("add 2026-12-29 -10 food", "add 2026-12-29 0 food", "add 2026-12-29 abc food", "add 2026-02-30 5 food")
    assert output.count("Error:") == 4
    assert "YYYY-MM-DD" in output
    assert "no expenses yet" in run("list")


def test_rule_4_table_is_lined_up_newest_first(run):
    output = run("add 2026-12-01 5 food", "add 2026-12-30 1234.5 entertainment film", "list")
    table = output[output.index("ID  Date") :].splitlines()[:3]
    assert table == [
        "ID  Date          Amount  Category       Note",
        " 2  2026-12-30  1,234.50  entertainment  film",
        " 1  2026-12-01      5.00  food",
    ]


@pytest.mark.parametrize("answer", ["n", "", "maybe"])
def test_rule_5_without_a_yes_nothing_is_deleted(run, answer):
    assert "Nothing was deleted." in run("add 2026-12-29 5 food", "delete 1", answer)
    assert "2026-12-29" in run("list")


def test_rule_5_yes_deletes_only_that_expense(run):
    run("add 2026-12-29 5 food", "add 2026-12-30 6 travel", "delete 1", "y")
    output = run("list")
    assert "travel" in output and "food" not in output


def test_rule_6_unknown_id(run):
    assert "Expense 999 was not found." in run("delete 999")
    assert "whole number" in run("delete abc")


def test_rule_7_summary(run):
    output = run("add 2026-12-01 250 food", "add 2026-12-02 50 food", "add 2026-12-03 100 travel", "summary 2026-12")
    assert "food    300.00\ntravel  100.00\nTOTAL   400.00\n" in output
    assert "no expenses in 2026-11" in run("summary 2026-11")
    assert "YYYY-MM" in run("summary 2026-13")


def test_rule_8_budget_warning_after_add_and_in_summary(run):
    output = run("budget 300", "add 2026-12-01 300 food")
    assert "WARNING" not in output  # exactly the budget is not over it
    assert "WARNING: you are 100.00 over your budget for 2026-12." in run("add 2026-12-02 100 food")
    assert "WARNING: you are 100.00 over" in run("summary 2026-12")


def test_budget_shows_sets_and_rejects(run):
    assert "No budget is set." in run("budget")
    assert "Your monthly budget is 5,000.00." in run("budget 5000")
    assert "Error:" in run("budget -1")
    assert "5,000.00" in run("budget")


def test_wrong_commands_get_a_clear_message(run):
    assert "Unknown command: hello" in run("hello")
    assert "Use it like this: add" in run("add 2026-12-29 5")
    assert "Use it like this: delete" in run("delete")
    assert "never closed" in run('add 2026-12-29 5 food "lunch')
    assert "Error" not in run("", "   ", "help")


def test_a_note_can_have_an_apostrophe_and_no_quotes(run):
    assert "don't repeat this" in run("add 2026-12-29 5 food don't repeat this", "list")


def test_a_damaged_file_closes_the_program(run, tmp_path):
    (tmp_path / "expenses.json").write_text("not json")
    output = run("add 2026-12-29 5 food")
    assert "damaged" in output and "Saved" not in output
    assert (tmp_path / "expenses.json").read_text() == "not json"


def test_if_saving_fails_the_expense_is_not_kept(run, monkeypatch):
    def broken_save(path, data):
        raise PermissionError("no permission")

    monkeypatch.setattr(tracker, "save_data", broken_save)
    output = run("add 2026-12-29 5 food", "list")
    assert "was not saved" in output and "no expenses yet" in output


def test_ctrl_c_closes_without_an_error_dump(monkeypatch, tmp_path, capsys):
    def press_ctrl_c(prompt):
        raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", press_ctrl_c)
    main.main(tmp_path / "expenses.json")
    assert "Goodbye." in capsys.readouterr().out
