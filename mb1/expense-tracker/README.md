# Expense Tracker

A command-line program that records what you spend and shows where the money goes each month. Use made-up data.

## Run it

You need Python 3.10 or newer, and nothing else. From the `cube-fde-practice` folder:

```
python mb1/expense-tracker/main.py
```

| Command | What it does |
|---|---|
| `add 2026-12-29 250 food "lunch"` | Saves an expense: date, amount, category and an optional note |
| `list` | Shows all expenses, newest first |
| `delete 3` | Removes the expense with ID 3, after asking |
| `summary 2026-12` | Shows the total per category and the grand total |
| `budget 5000` | Sets the monthly budget; `budget` alone shows it |
| `help` | Lists the commands |
| `quit` | Closes the program |

Your expenses are saved in `expenses.json`, next to `main.py`. Git ignores that file.

## Test it

From the `cube-fde-practice` folder:

```
python -m pip install -r requirements.txt
python -m pytest mb1/expense-tracker
```

## Files

| File | What it is |
|---|---|
| `main.py` | Reads commands and prints results |
| `tracker.py` | The rules: checking, adding, totals and saving |
| `test_main.py`, `test_tracker.py` | The tests |

The plan is in `design/expense-tracker/`.

## What I learned

- **Saving data:** the program writes a second file and swaps it in, so stopping halfway cannot damage the old one.
- **Checking input:** every check runs before anything changes, so bad input never leaves half an expense behind.
- **Money:** `Decimal` adds amounts exactly. With `float`, `0.1 + 0.2` is not exactly `0.3`.
- **Summaries:** a dictionary with one total per category is enough to group the expenses.
