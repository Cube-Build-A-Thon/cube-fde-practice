"""Expense tracker: reads commands and prints results. Run it with: python main.py"""

import copy
import shlex
import sys
from pathlib import Path

import tracker

DATA_FILE = Path(__file__).parent / "expenses.json"

USAGE = {
    "add": 'add <date> <amount> <category> [note]   for example: add 2026-12-29 250 food "lunch"',
    "list": "list",
    "delete": "delete <id>   for example: delete 3",
    "summary": "summary <month>   for example: summary 2026-12",
    "budget": "budget [amount]   for example: budget 5000",
    "help": "help",
    "quit": "quit",
}


def split_command(line):
    """Split a line into words, keeping "text in double quotes" together."""
    words = shlex.shlex(line, posix=True)
    words.whitespace_split = True
    words.quotes = '"'  # only double quotes, so a note can contain: don't
    words.escape = ""
    words.commenters = ""
    try:
        return list(words)
    except ValueError:
        raise ValueError('A quote mark (") was opened but never closed.') from None


def money(amount):
    return f"{amount:,.2f}"


def save_change(data, changed, path):
    """Save first, and only then update the data in memory, so the two always match."""
    tracker.save_data(path, changed)
    data.update(changed)


def print_budget_warning(data, month):
    over = tracker.amount_over_budget(data, month)
    if over > 0:
        print(f"WARNING: you are {money(over)} over your budget for {month}.")


# ---------- One function for each command ----------


def do_add(words, data, path):
    date, amount, category = words[:3]
    note = " ".join(words[3:])  # a note also works without quotes
    changed = copy.deepcopy(data)
    expense = tracker.add_expense(changed, date, amount, category, note)
    save_change(data, changed, path)
    print(f"Saved with ID {expense['id']}.")
    print_budget_warning(data, date[:7])


def do_list(data):
    expenses = tracker.sort_expenses(data)
    if not expenses:
        print("There are no expenses yet.")
        return
    rows = [("ID", "Date", "Amount", "Category", "Note")]
    for e in expenses:
        rows.append((str(e["id"]), e["date"], money(tracker.Decimal(e["amount"])), e["category"], e["note"]))
    # Each column is as wide as its longest value.
    widths = [max(len(row[i]) for row in rows) for i in range(4)]
    for row in rows:
        print(f"{row[0]:>{widths[0]}}  {row[1]:<{widths[1]}}  {row[2]:>{widths[2]}}  {row[3]:<{widths[3]}}  {row[4]}".rstrip())


def do_delete(words, data, path):
    if not (words[0].isascii() and words[0].isdigit()):
        raise ValueError(f"'{words[0]}' is not an ID. An ID is a whole number, such as 3.")
    expense_id = int(words[0])
    expense = tracker.find_expense(data, expense_id)
    if expense is None:
        print(f"Expense {expense_id} was not found.")
        return
    print(f"{expense['date']}  {money(tracker.Decimal(expense['amount']))}  {expense['category']}  {expense['note']}".rstrip())
    answer = input("Delete this expense? (y/n) ")
    if answer.strip().lower() not in ("y", "yes"):
        print("Nothing was deleted.")
        return
    changed = copy.deepcopy(data)
    tracker.delete_expense(changed, expense_id)
    save_change(data, changed, path)
    print(f"Expense {expense_id} was deleted.")


def do_summary(words, data):
    month = tracker.check_month(words[0])
    totals, grand_total = tracker.summarise(data, month)
    if not totals:
        print(f"There are no expenses in {month}.")
        return
    width = max(len(name) for name in [*totals, "TOTAL"])
    number_width = len(money(grand_total))
    for category in sorted(totals):
        print(f"{category:<{width}}  {money(totals[category]):>{number_width}}")
    print(f"{'TOTAL':<{width}}  {money(grand_total)}")
    print_budget_warning(data, month)


def do_budget(words, data, path):
    if words:
        changed = copy.deepcopy(data)
        changed["budget"] = str(tracker.check_amount(words[0]))
        save_change(data, changed, path)
    if data["budget"] is None:
        print("No budget is set.")
    else:
        print(f"Your monthly budget is {money(tracker.Decimal(data['budget']))}.")


# ---------- Running ----------


def run_command(line, data, path):
    """Run one line. Returns False when the program should close."""
    try:
        words = split_command(line)
        if not words:
            return True
        command, words = words[0].lower(), words[1:]
        count = len(words)

        if command not in USAGE:
            print(f"Unknown command: {command}. Type help to see the commands.")
        elif command == "add" and count >= 3:
            do_add(words, data, path)
        elif command == "list" and count == 0:
            do_list(data)
        elif command == "delete" and count == 1:
            do_delete(words, data, path)
        elif command == "summary" and count == 1:
            do_summary(words, data)
        elif command == "budget" and count <= 1:
            do_budget(words, data, path)
        elif command == "help":
            print("\n".join(USAGE.values()))
        elif command == "quit":
            return False
        else:
            print(f"Use it like this: {USAGE[command]}")
    except ValueError as error:
        print(f"Error: {error}")
    except OSError as error:
        print(f"Error: the change was not saved. {error}")
    return True


def main(path=DATA_FILE):
    # Show "?" instead of crashing if the terminal cannot display a character.
    sys.stdout.reconfigure(errors="replace")
    try:
        data = tracker.load_data(path)
    except (ValueError, OSError) as error:
        print(f"Error: {error}")
        print("The file was not changed. Fix it, or move it away to start with no expenses.")
        return

    print("Expense tracker. Type help to see the commands.")
    try:
        while run_command(input("> "), data, path):
            pass
    except (KeyboardInterrupt, EOFError):  # Ctrl+C, or no more input
        print()
    print("Goodbye.")


if __name__ == "__main__":
    main()
