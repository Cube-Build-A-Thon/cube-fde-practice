"""The menu, questions and messages. The rules live in tracker.py and the file in storage.py."""

import copy
import os
from datetime import date

from storage import load_data, save_data
from tracker import (
    CATEGORIES,
    add_expense,
    budget_warning,
    delete_expense,
    find_expense,
    format_summary,
    format_table,
    parse_amount,
    parse_category,
    parse_date,
    parse_id,
    parse_month,
    sort_expenses,
)

# expenses.json always sits next to main.py, wherever the program is started from.
HERE = os.path.dirname(os.path.abspath(__file__))
EXPENSES_PATH = os.path.join(HERE, "expenses.json")

MENU = """
Expense Tracker
1. Add an expense
2. List expenses
3. Delete an expense
4. Monthly summary
5. Set monthly budget
6. Exit
"""


def ask(question, check, default=None):
    """Ask until the answer passes `check`. Enter gives `default`, if there is one."""
    while True:
        text = input(question)
        if text.strip() == "" and default is not None:
            return default
        try:
            return check(text)
        except ValueError as error:
            print(error)


def save_change(path, old, new):
    """Save the changed copy and return it. If saving fails, show an error and return the old data."""
    try:
        save_data(path, new)
        return new
    except OSError:
        print("Error: the change was not saved. The file is unchanged.")
        return old


def add_menu(path, data):
    expense_date = ask(
        "Date (YYYY-MM-DD, Enter for today): ", parse_date, default=date.today().isoformat()
    )
    amount = ask("Amount: ", parse_amount)
    category = ask(f"Category ({', '.join(CATEGORIES)}): ", parse_category)
    note = ask("Note (optional, Enter to skip): ", str.strip, default="")

    new = copy.deepcopy(data)
    expense_id = add_expense(new, expense_date, amount, category, note)
    result = save_change(path, data, new)
    if result is new:
        print(f"Saved expense {expense_id}.")
        warning = budget_warning(result, expense_date[:7])
        if warning:
            print(warning)
    return result


def list_menu(data):
    print(format_table(sort_expenses(data)))


def delete_menu(path, data):
    expense_id = ask("ID to delete: ", parse_id)
    expense = find_expense(data, expense_id)
    if expense is None:
        print(f"Expense {expense_id} was not found.")
        return data

    print(format_table([expense]))
    answer = input("Delete this expense? Type y to delete: ").strip().lower()
    if answer not in ("y", "yes"):
        print(f"Expense {expense_id} was kept.")
        return data

    new = copy.deepcopy(data)
    delete_expense(new, expense_id)
    result = save_change(path, data, new)
    if result is new:
        print(f"Expense {expense_id} deleted.")
    return result


def summary_menu(data):
    month = ask(
        "Month (YYYY-MM, Enter for this month): ",
        parse_month,
        default=date.today().strftime("%Y-%m"),
    )
    print(format_summary(data, month))
    warning = budget_warning(data, month)
    if warning:
        print(warning)


def budget_menu(path, data):
    if data["budget"] is not None:
        print(f"Current budget: {data['budget']}")
    value = ask("New monthly budget: ", parse_amount)
    new = copy.deepcopy(data)
    new["budget"] = value
    result = save_change(path, data, new)
    if result is new:
        print(f"Budget set to {value}.")
    return result


def main(path=EXPENSES_PATH):
    try:
        data = load_data(path)
    except ValueError as error:
        print(error)
        return

    try:
        while True:
            print(MENU)
            choice = input("Choose 1-6: ").strip()
            if choice == "6":
                print("Goodbye.")
                break
            elif choice == "1":
                data = add_menu(path, data)
            elif choice == "2":
                list_menu(data)
            elif choice == "3":
                data = delete_menu(path, data)
            elif choice == "4":
                summary_menu(data)
            elif choice == "5":
                data = budget_menu(path, data)
            else:
                print("Error: choose a number from 1 to 6.")
    except KeyboardInterrupt:
        print("\nClosed. Anything unfinished was not saved.")


if __name__ == "__main__":
    main()
