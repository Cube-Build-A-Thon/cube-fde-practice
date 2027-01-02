"""Loads and saves the expenses file. The only file that touches expenses.json."""

import json
import os

from tracker import parse_amount, parse_category, parse_date


def empty_data():
    return {"next_id": 1, "budget": None, "expenses": []}


def load_data(path):
    """Read the file. A missing file gives empty data. A damaged file raises ValueError
    and is left alone."""
    if not os.path.exists(path):
        return empty_data()
    message = (
        f"Error: {os.path.basename(path)} is damaged and could not be read. "
        "The program has stopped and the file was not changed."
    )
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        raise ValueError(message) from None
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("next_id"), int)
        or not (data.get("budget") is None or isinstance(data.get("budget"), str))
        or not isinstance(data.get("expenses"), list)
    ):
        raise ValueError(message)
    try:
        if data["budget"] is not None:
            parse_amount(data["budget"])
        for expense in data["expenses"]:
            if not isinstance(expense.get("id"), int) or not isinstance(expense.get("note"), str):
                raise ValueError(message)
            parse_date(expense["date"])
            parse_amount(expense["amount"])
            if parse_category(expense["category"]) != expense["category"]:
                raise ValueError(message)
    except (ValueError, TypeError, KeyError, AttributeError):
        raise ValueError(message) from None
    return data


def save_data(path, data):
    """Write a temporary file, then swap it in, so a failed save cannot spoil the old file.
    Raises OSError if the save fails."""
    temporary = os.fspath(path) + ".tmp"
    with open(temporary, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(temporary, path)
