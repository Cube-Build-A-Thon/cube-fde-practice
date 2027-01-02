"""The rules of the expense tracker. No questions, no printing, no file access here."""

import re
from datetime import datetime
from decimal import Decimal

CATEGORIES = ["Food", "Transport", "Bills", "Shopping", "Health", "Fun", "Other"]
NOTE_SHORT_LENGTH = 30

AMOUNT_PATTERN = re.compile(r"[0-9]+(\.[0-9]{1,2})?")
DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
MONTH_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}")
ID_PATTERN = re.compile(r"[0-9]+")


# --- Checking what was typed. Each returns a clean value or raises ValueError. ---

def parse_amount(text):
    """Accept digits with up to 2 decimal places, above 0. Returns text like '350.50'."""
    text = text.strip()
    message = "Error: the amount must be a number above 0, such as 350.50."
    if not AMOUNT_PATTERN.fullmatch(text):
        raise ValueError(message)
    value = Decimal(text)
    if value <= 0:
        raise ValueError(message)
    return f"{value:.2f}"


def parse_date(text):
    """Accept only a real date written as YYYY-MM-DD."""
    text = text.strip()
    if not DATE_PATTERN.fullmatch(text):
        raise ValueError("Error: use the date format YYYY-MM-DD, such as 2026-02-28.")
    try:
        datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        raise ValueError(
            f"Error: {text} is not a real date. Use YYYY-MM-DD, such as 2026-02-28."
        ) from None
    return text


def parse_month(text):
    """Accept only a real month written as YYYY-MM."""
    text = text.strip()
    if not MONTH_PATTERN.fullmatch(text):
        raise ValueError("Error: use the month format YYYY-MM, such as 2026-12.")
    try:
        datetime.strptime(text, "%Y-%m")
    except ValueError:
        raise ValueError(
            f"Error: {text} is not a real month. Use the format YYYY-MM, such as 2026-12."
        ) from None
    return text


def parse_category(text):
    """Accept one of CATEGORIES. Capitals do not matter."""
    wanted = text.strip().lower()
    for category in CATEGORIES:
        if category.lower() == wanted:
            return category
    raise ValueError("Error: choose one of: " + ", ".join(CATEGORIES) + ".")


def parse_id(text):
    """Accept only a whole number."""
    text = text.strip()
    if not ID_PATTERN.fullmatch(text):
        raise ValueError("Error: the ID must be a whole number, such as 4.")
    return int(text)


# --- Working with the data ---

def add_expense(data, date, amount, category, note):
    """Add an expense with the next ID and return that ID."""
    expense_id = data["next_id"]
    data["expenses"].append(
        {"id": expense_id, "date": date, "amount": amount, "category": category, "note": note}
    )
    data["next_id"] = expense_id + 1
    return expense_id


def find_expense(data, expense_id):
    """Return the expense with this ID, or None."""
    return next((e for e in data["expenses"] if e["id"] == expense_id), None)


def delete_expense(data, expense_id):
    """Remove the expense with this ID."""
    data["expenses"] = [e for e in data["expenses"] if e["id"] != expense_id]


def sort_expenses(data):
    """Newest date first. For the same date, the higher ID (added later) comes first."""
    return sorted(data["expenses"], key=lambda e: (e["date"], e["id"]), reverse=True)


def month_totals(data, month):
    """Return (rows, grand_total). Rows are (category, total), largest first."""
    totals = {}
    for e in data["expenses"]:
        if e["date"][:7] == month:
            totals[e["category"]] = totals.get(e["category"], Decimal("0")) + Decimal(e["amount"])
    rows = sorted(totals.items(), key=lambda row: row[1], reverse=True)
    grand_total = sum(totals.values(), Decimal("0"))
    return rows, grand_total


def budget_warning(data, month):
    """Return a warning if spending in this month is over the budget, otherwise None."""
    if data["budget"] is None:
        return None
    _, total = month_totals(data, month)
    budget = Decimal(data["budget"])
    if total <= budget:
        return None
    return f"Warning: you are {total - budget:.2f} over your budget of {budget:.2f} for {month}."


# --- Making text to show ---

def format_table(expenses):
    """Return a lined-up table of expenses, or 'No expenses yet.'"""
    if not expenses:
        return "No expenses yet."
    header = f"{'ID':>4}  {'Date':<10}  {'Category':<10}  {'Amount':>10}  Note"
    lines = [header, "-" * len(header)]
    for e in expenses:
        note = e["note"]
        if len(note) > NOTE_SHORT_LENGTH:
            note = note[: NOTE_SHORT_LENGTH - 3] + "..."
        lines.append(
            f"{e['id']:>4}  {e['date']:<10}  {e['category']:<10}  {e['amount']:>10}  {note}"
        )
    return "\n".join(lines)


def format_summary(data, month):
    """Return the category totals for a month, or 'No expenses in ...'."""
    rows, grand_total = month_totals(data, month)
    if not rows:
        return f"No expenses in {month}."
    lines = [f"Summary for {month}"]
    for category, total in rows:
        lines.append(f"{category:<12}{total:>10.2f}")
    lines.append("-" * 22)
    lines.append(f"{'Total':<12}{grand_total:>10.2f}")
    return "\n".join(lines)
