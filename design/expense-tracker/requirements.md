# Expense Tracker: Requirements

## Goal

A command-line program that records what a person spends and shows where the money goes each month. All data is made up.

## Commands

The program shows a `>` prompt and waits for a command.

| Command | Example | What it does |
|---|---|---|
| `add <date> <amount> <category> [note]` | `add 2026-12-29 250 food "lunch"` | Saves an expense |
| `list` | `list` | Shows all expenses |
| `delete <id>` | `delete 3` | Removes one expense, after asking |
| `summary <month>` | `summary 2026-12` | Totals for one month |
| `budget [amount]` | `budget 5000` | Sets the monthly budget; with no amount, shows it |
| `help` | `help` | Lists the commands |
| `quit` | `quit` | Closes the program |

## Rules

| # | If the user does this | This must happen |
|---|---|---|
| 1 | Adds an expense (date, amount, category, note) | It is saved and gets its own ID |
| 2 | Enters an amount of 0, a negative number or text | A clear error; nothing is saved |
| 3 | Enters a date that does not exist, such as 2026-02-30 | A clear error that shows the right format |
| 4 | Lists expenses | A neat table, newest date first |
| 5 | Deletes using an ID | That one expense is removed, after the user confirms |
| 6 | Deletes an ID that does not exist | The message says it was not found |
| 7 | Asks for a monthly summary | Total per category and the grand total |
| 8 | Spends more than the monthly budget | A warning that shows how much they are over |
| 9 | Closes and reopens the program | All expenses are still there |

## Details we decided

The brief leaves these open.

- IDs count up from 1 and are never used again, even after a delete.
- Amounts have at most 2 decimal places and no currency sign or commas: `250` or `250.50`. The largest is 1,000,000,000.
- Categories are saved in small letters, so `Food` and `food` are the same category.
- The note is optional.
- Expenses on the same date are listed with the highest ID first.
- One budget applies to every month. Spending exactly the budget is not over it.
- The budget warning appears after an `add` and in `summary`.
- Only `y` or `yes` confirms a delete. Anything else keeps the expense.

## Error and edge cases

| Situation | What must happen |
|---|---|
| Unknown command, or a missing part of a command | A message that shows the right way to type it |
| An empty line | Nothing; the prompt appears again |
| A quote mark that is never closed | A clear error; nothing is saved |
| `delete abc` | A message that the ID must be a whole number |
| `summary 2026-13` | A clear error that shows the right format |
| `list` or `summary` with nothing to show | A message says there are no expenses |
| The data file does not exist yet | The program starts with no expenses |
| The data file is damaged | A clear message; the program closes and leaves the file as it is |
| The data file cannot be written | A clear message that the change was not saved |
| Ctrl+C is pressed | The program closes without an error dump |

## How I will check each rule

| Rule | Check |
|---|---|
| 1 | `add 2026-12-29 250 food "lunch"`, then another: they get IDs 1 and 2 |
| 2 | Try `0`, `-10` and `abc` as the amount: each shows an error and `list` has not changed |
| 3 | Try `2026-02-30`: the error shows `YYYY-MM-DD` |
| 4 | Add three dates out of order: `list` shows the newest first |
| 5 | `delete 1` and answer `n`: it stays. Answer `y`: only that one is gone |
| 6 | `delete 999`: the message says it was not found |
| 7 | Add food 250, food 50 and travel 100 in one month: food 300, travel 100, total 400 |
| 8 | `budget 300` with 400 spent: the warning says 100 over |
| 9 | `quit`, start again, `list`: the same expenses are there |

## Not included

CSV export, search, bar charts, editing an expense and separate budgets per category.
