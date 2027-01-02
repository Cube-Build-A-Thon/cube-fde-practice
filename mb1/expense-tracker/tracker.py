"""The rules of the expense tracker. Nothing here reads the keyboard or prints."""

import json
import os
import re
from datetime import datetime
from decimal import Decimal

LARGEST_AMOUNT = Decimal("1000000000")


def new_data():
    return {"next_id": 1, "budget": None, "expenses": []}


# ---------- Checking input ----------
# Each check returns a clean value, or raises ValueError with a message for the user.


def check_amount(text):
    # Digits, then an optional dot with 1 or 2 more digits. This also rejects "-10" and "abc".
    if not re.fullmatch(r"[0-9]+(\.[0-9]{1,2})?", text) or Decimal(text) == 0:
        raise ValueError(f"'{text}' is not a valid amount. Use a number above 0, such as 250 or 250.50.")
    amount = Decimal(text)
    if amount > LARGEST_AMOUNT:
        raise ValueError(f"The amount is too large. The most is {LARGEST_AMOUNT:,}.")
    return amount


def check_date(text):
    message = f"'{text}' is not a real date. Use YYYY-MM-DD, such as 2026-12-29."
    try:
        date = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(message) from None
    # strptime also accepts "2026-1-5". Dates must have one shape to sort correctly as text.
    if date.isoformat() != text:
        raise ValueError(message)
    return text


def check_month(text):
    try:
        check_date(text + "-01")
    except ValueError:
        raise ValueError(f"'{text}' is not a real month. Use YYYY-MM, such as 2026-12.") from None
    return text


def check_category(text):
    category = text.strip().lower()
    if not category:
        raise ValueError("The category cannot be empty.")
    return category


# ---------- Expenses ----------


def add_expense(data, date, amount, category, note=""):
    # Every check runs before anything changes, so bad input leaves the data alone.
    expense = {
        "id": data["next_id"],
        "date": check_date(date),
        "amount": str(check_amount(amount)),
        "category": check_category(category),
        "note": note,
    }
    data["expenses"].append(expense)
    data["next_id"] += 1
    return expense


def sort_expenses(data):
    """Newest date first. On the same date, highest ID first."""
    return sorted(data["expenses"], key=lambda e: (e["date"], e["id"]), reverse=True)


def find_expense(data, expense_id):
    for expense in data["expenses"]:
        if expense["id"] == expense_id:
            return expense
    return None


def delete_expense(data, expense_id):
    data["expenses"] = [e for e in data["expenses"] if e["id"] != expense_id]


# ---------- Totals ----------


def summarise(data, month):
    """Return (total for each category, grand total) for a month such as 2026-12."""
    totals = {}
    for expense in data["expenses"]:
        if expense["date"].startswith(month + "-"):
            category = expense["category"]
            totals[category] = totals.get(category, Decimal(0)) + Decimal(expense["amount"])
    return totals, sum(totals.values(), Decimal(0))


def amount_over_budget(data, month):
    if data["budget"] is None:
        return Decimal(0)
    total = summarise(data, month)[1]
    return max(total - Decimal(data["budget"]), Decimal(0))


# ---------- Saving ----------


def load_data(path):
    """Read the saved data. Raises ValueError if the file is damaged."""
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        check_data(data)
    except FileNotFoundError:
        return new_data()
    except (ValueError, KeyError, TypeError, AttributeError):
        raise ValueError(f"The data file is damaged: {path}") from None
    return data


def check_data(data):
    """Raise an error if the loaded data does not have the shape we save."""
    if data["budget"] is not None:
        check_amount(data["budget"])
    ids = []
    for expense in data["expenses"]:
        check_date(expense["date"])
        check_amount(expense["amount"])
        check_category(expense["category"])
        if type(expense["id"]) is not int or type(expense["note"]) is not str:
            raise ValueError("wrong type")
        ids.append(expense["id"])
    if type(data["next_id"]) is not int or data["next_id"] <= max(ids, default=0):
        raise ValueError("next_id is wrong")
    if len(ids) != len(set(ids)):
        raise ValueError("an ID is used twice")


def save_data(path, data):
    # Write a second file, then swap it in. If this stops halfway, the old file is still whole.
    temporary = f"{path}.tmp"
    with open(temporary, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
    os.replace(temporary, path)
