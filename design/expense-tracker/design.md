# Expense Tracker: Design

Based on [requirements.md](requirements.md).

## Language and libraries

Python 3.10 or newer. The program uses only what comes with Python. The tests use `pytest`, which is already in the repository's `requirements.txt`.

## Folder structure

```
mb1/expense-tracker/
  main.py            reads commands and prints results
  tracker.py         the rules: checking, adding, totals, saving
  test_tracker.py    tests for the rules
  test_main.py       tests for the commands, as a user would type them
  README.md          what it does, how to run it, what I learned
  .gitignore         keeps expenses.json out of Git
  expenses.json      the saved data; the program creates it
```

The rules are kept apart from the typing and printing, so they can be tested without a keyboard.

## Saved data

`expenses.json` looks like this:

```json
{
  "next_id": 2,
  "budget": "5000",
  "expenses": [
    {"id": 1, "date": "2026-12-29", "amount": "250", "category": "food", "note": "lunch"}
  ]
}
```

`budget` is `null` until the user sets one.

## Functions in tracker.py

| Function | What it does | Rules |
|---|---|---|
| `check_amount(text)` | Returns the amount, or raises a clear error | 2 |
| `check_date(text)` | Returns the date, or raises a clear error | 3 |
| `check_month(text)` | Same, for `YYYY-MM` | 7 |
| `add_expense(data, date, amount, category, note)` | Checks everything, then adds it with a new ID | 1 |
| `sort_expenses(data)` | Newest date first | 4 |
| `find_expense(data, id)` | Returns the expense, or `None` | 5, 6 |
| `delete_expense(data, id)` | Removes one expense | 5 |
| `summarise(data, month)` | Total per category and the grand total | 7 |
| `amount_over_budget(data, month)` | How much over, or 0 | 8 |
| `load_data(path)` and `save_data(path, data)` | Read and write the JSON file | 9 |

## Functions in main.py

| Function | What it does |
|---|---|
| `split_command(line)` | Splits a line into words, keeping `"text in quotes"` together |
| `run_command(line, data, path)` | Picks the right action and prints the result |
| `main()` | Loads the data, then repeats: read, run, print |

## Flow

```
Start -> load expenses.json -- damaged? --> message, close
                |
                v
      +--> read a command <-------------------+
      |         |                             |
      |     understood? -- no --> show help --+
      |         | yes                         |
      |         v                             |
      |   input valid? --- no --> show error -+
      |         | yes
      |         v
      |   do it, save if something changed
      |         |
      |         v
      +---- print the result          quit --> close
```

## Four choices worth explaining

**Money uses `Decimal`, not `float`.** With `float`, `0.1 + 0.2` gives `0.30000000000000004`. `Decimal` adds money exactly. JSON has no `Decimal` type, so amounts are saved as text.

**`next_id` is saved.** Using "highest ID + 1" would give a deleted expense's ID to a new one.

**Saving uses a temporary file.** The program writes the new data to a second file, then swaps it in. If it stops halfway, the old data is still whole.

**A damaged file is never overwritten.** Starting empty would look harmless, but the next save would wipe out the user's data.

## Test plan

Build in this order, and run the program after each step.

| Step | Build | Check |
|---|---|---|
| 1 | Checks for amount, date and month | Rules 2 and 3 |
| 2 | Add, save and load | Rules 1 and 9 |
| 3 | The prompt, with `add`, `list`, `help` and `quit` | Rule 4, unknown commands, unclosed quotes |
| 4 | Delete | Rules 5 and 6 |
| 5 | Summary | Rule 7 |
| 6 | Budget | Rule 8, and spending exactly the budget |
| 7 | File problems | Damaged, missing and read-only data file |

The tests use a temporary folder, so they never touch the real `expenses.json`. At the end, go through every rule in `requirements.md` once by hand.
