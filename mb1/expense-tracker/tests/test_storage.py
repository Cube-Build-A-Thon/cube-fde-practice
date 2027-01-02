import os

import pytest

from storage import load_data, save_data


def test_saved_expenses_budget_and_next_id_load_back_the_same(tmp_path):
    path = tmp_path / "expenses.json"
    data = {
        "next_id": 6,
        "budget": "2000.00",
        "expenses": [
            {"id": 5, "date": "2026-12-12", "amount": "480.00",
             "category": "Fun", "note": "Cinema and dinner"},
        ],
    }
    save_data(path, data)
    assert load_data(path) == data


def test_missing_file_gives_empty_data(tmp_path):
    assert load_data(tmp_path / "expenses.json") == {
        "next_id": 1, "budget": None, "expenses": [],
    }


def test_damaged_file_raises_and_is_left_unchanged(tmp_path):
    path = tmp_path / "expenses.json"
    path.write_text("abc", encoding="utf-8")
    with pytest.raises(ValueError, match="damaged"):
        load_data(path)
    assert path.read_text(encoding="utf-8") == "abc"


def test_failed_save_leaves_the_old_file_unchanged(tmp_path):
    path = tmp_path / "expenses.json"
    save_data(path, {"next_id": 2, "budget": None, "expenses": []})
    before = path.read_text(encoding="utf-8")
    # A folder where the temporary file should go makes the save fail.
    os.mkdir(str(path) + ".tmp")
    with pytest.raises(OSError):
        save_data(path, {"next_id": 9, "budget": None, "expenses": []})
    assert path.read_text(encoding="utf-8") == before
