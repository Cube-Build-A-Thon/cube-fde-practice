# Expense Tracker: design

Status: draft for the project owner to review, 31 December 2026.
Based on `requirements.md`. Codes such as R3 and E8 refer to the rules and error cases there.

## 1. Language and libraries

| Choice | What we use | Why |
|---|---|---|
| Language | Python 3.11 or newer | Same as the Snake game |
| Dates | `datetime`, built into Python | It knows which dates are real, such as no 30 February |
| Money | `Decimal`, built into Python | Ordinary decimals can be slightly off: `0.1 + 0.2` gives `0.30000000000000004` |
| Saving | `json`, built into Python | A text file you can open and read |
| Tests | `pytest` | The only thing to install |

Install it once with `python -m pip install pytest`. Then, inside `mb1/expense-tracker/`, start the program with `python main.py`.

## 2. Folder structure

```
mb1/
└── expense-tracker/
    ├── requirements.md      what the program must do
    ├── design.md            this file
    ├── requirements.txt     one line: pytest
    ├── main.py              the menu, questions and messages
    ├── tracker.py           the rules
    ├── storage.py           loads and saves the file
    ├── expenses.json        made by the program on the first save
    └── tests/
        ├── test_tracker.py
        ├── test_storage.py
        └── test_main.py
```

**The main idea:** only `main.py` asks questions and prints. `tracker.py` takes values and gives back answers, so it is easy to test. `storage.py` is the only file that touches `expenses.json`.

## 3. The program's data

Everything is in one dictionary called `data`. It looks the same in the program and in `expenses.json`:

```json
{
  "next_id": 6,
  "budget": "2000.00",
  "expenses": [
    {"id": 5, "date": "2026-12-12", "amount": "480.00",
     "category": "Fun", "note": "Cinema and dinner"}
  ]
}
```

- `next_id` only goes up, so a deleted ID is never used again.
- `budget` is `null` in the file (`None` in Python) until you set one.
- Amounts are kept as text and turned into `Decimal` for adding up, so no cents are lost.
- Dates written as YYYY-MM-DD sort correctly as text, and the first 7 characters are the month.

## 4. Files and functions

### tracker.py: the rules

At the top is the list `CATEGORIES`: Food, Transport, Bills, Shopping, Health, Fun, Other. Change it there if you want different ones.

**Checking what was typed.** Each function returns the clean value, or raises a `ValueError` holding the message to show.

| Function | What it does | Covers |
|---|---|---|
| `parse_amount(text)` | Accepts only digits with up to 2 decimal places, above 0. Returns text such as `"350.50"`. Used for the budget too | R2, E1, E8 |
| `parse_date(text)` | Accepts only a real date in the form YYYY-MM-DD | R3, E2 |
| `parse_month(text)` | Accepts only a real month in the form YYYY-MM | E7 |
| `parse_category(text)` | Accepts only a name in `CATEGORIES`. Capitals do not matter | E3 |
| `parse_id(text)` | Accepts only a whole number | E4 |

**Working with the data**

| Function | What it does | Covers |
|---|---|---|
| `add_expense(data, date, amount, category, note)` | Adds the expense with the next ID and returns that ID | R1 |
| `find_expense(data, expense_id)` | Returns the expense, or `None` if there is none | R6 |
| `delete_expense(data, expense_id)` | Removes that one expense | R5 |
| `sort_expenses(data)` | Returns the expenses newest first. For the same date, the higher ID is first | R4 |
| `month_totals(data, month)` | Returns the total for each category, largest first, and the grand total | R7 |
| `budget_warning(data, month)` | Returns the warning text, or `None` if there is no budget or you are not over it | R8, E9, E10 |

**Making text to show**

| Function | What it does | Covers |
|---|---|---|
| `format_table(expenses)` | Returns the lined-up table, or "No expenses yet". Shortens notes over 30 characters | R4, E6, E16 |
| `format_summary(data, month)` | Returns the summary, or "No expenses in ..." | R7, E6 |

### storage.py: the file

`path` is passed in so that tests can use a temporary file instead of your real one.

| Function | What it does | Covers |
|---|---|---|
| `load_data(path)` | Reads the file. A missing file gives empty data. A damaged file raises a `ValueError` and is left alone | R9, E12, E13 |
| `save_data(path, data)` | Writes a temporary file first, then swaps it in, so a failed save cannot spoil the old file | R9, E14 |

### main.py: the menu

| Function | What it does | Covers |
|---|---|---|
| `ask(question, check, default=None)` | Asks, runs one of the `parse_` functions, and shows the error and asks again until the answer is good. Enter gives the default, if there is one | R2, R3, E1 to E4, E7, E8 |
| `save_change(path, old, new)` | Saves the changed copy and returns it. If saving fails, shows an error and returns the old data | E14 |
| `add_menu(path, data)` | Asks the 4 questions, adds, saves, then shows any warning | R1, R8 |
| `list_menu(data)` | Prints the table | R4 |
| `delete_menu(path, data)` | Finds the expense, shows it, asks you to confirm, then deletes and saves | R5, R6, E5 |
| `summary_menu(data)` | Asks for a month, then prints the summary and any warning | R7, R8 |
| `budget_menu(path, data)` | Asks for the budget and saves it | R8, E8 |
| `main()` | Loads the file, then repeats the menu until Exit. Stops politely on a damaged file or Ctrl+C | E11, E13, E15 |

Every change is made on a copy of `data` (`copy.deepcopy`). The copy replaces the original only after it is saved, so the screen and the file always agree. The three functions that change something return the data to carry on with.

`expenses.json` is always kept next to `main.py`, wherever the program is started from.

## 5. Flow diagram

```
     Start main.py
           |
           v
   Load expenses.json ---- damaged ----> Show a message
           |                             and stop
           v
+---> Show the menu ------- 6 Exit ----> Stop
|          |
|          | 1 to 5
|          v
|     Ask a question <-------+
|          |                 |
|          v                 |
|     Is the answer OK? -no--+  (show the error)
|          |
|         yes, and no more questions
|          v
|     Does it change anything?
|          |            |
|         yes           no (list or summary)
|          v            |
|     Save the file     |
|          |            |
|          v            v
+----- Show the result and any warning
```

- List has no questions, so it goes straight to the result.
- Delete with an unknown ID, or without a "yes", skips saving and says so.

**Example, adding expense 5:** `main.py` asks for the four values, and `tracker.py` checks each one and adds the expense with ID 5. `storage.py` saves the file. Then `tracker.py` finds that December is at 2150.50 with a budget of 2000.00, and `main.py` prints the warning.

## 6. Test plan

### Automatic tests

Run `python -m pytest` inside `mb1/expense-tracker/`. Most tests start with the five made-up expenses from section 6 of `requirements.md`.

**test_tracker.py**

| Test | Covers |
|---|---|
| Adding five expenses gives IDs 1 to 5 and keeps every value | R1 |
| After deleting ID 5, the next expense gets ID 6 | R1 |
| `0`, `-50`, `abc`, empty, `10.555`, `1,200`, `nan` and `1e5` are all refused as amounts | R2, E1 |
| `2026-02-30`, `05/12/2026` and `2026-2-3` are refused, and the message shows YYYY-MM-DD | R3, E2 |
| `Fod` is refused as a category, and the message shows the list | E3 |
| `abc` is refused as an ID | E4 |
| `2026-13` is refused as a month, and the message shows YYYY-MM | E7 |
| Sorting gives the IDs 5, 4, 3, 2, 1 | R4 |
| Deleting ID 4 leaves the other four unchanged | R5 |
| Looking for ID 99 gives `None` | R6 |
| The December totals match the expected summary, without the November expense | R7 |
| A budget of 2000 gives no warning for expenses 1 to 4, and "150.50 over" after expense 5 | R8 |
| No budget gives no warning, even after adding 99999 | E9 |
| A budget of 2150.50 gives no warning; adding 0.01 gives "0.01 over" | E10 |
| An empty list and an empty month give the right "No expenses" messages | E6 |
| A 200-character note is shortened in the table but kept in full in the data | E16 |

**test_storage.py**

| Test | Covers |
|---|---|
| Saved expenses, budget and next ID are loaded back the same | R9 |
| A missing file gives empty data | E12 |
| A file containing `abc` raises an error and still contains `abc` | E13 |
| When a save fails, the old file is unchanged | E14 |

**test_main.py** (uses pytest's `monkeypatch` to type the answers for you)

| Test | Covers |
|---|---|
| Typing a wrong amount and then a right one shows the error and saves one expense only | R2 |
| Typing `2026-02-30` and then a real date does the same | R3 |
| Going over the budget shows the warning and still saves the expense | R8 |
| Deleting ID 4 with `y` removes it; `n` or just Enter keeps it | R5, E5 |
| Deleting ID 99 says it was not found | R6 |
| Typing `0`, `-1` and `abc` as a new budget shows errors, and the old budget stays until a good value is given | E8 |
| When a save fails, an error is shown and the old data is kept | E14 |

### Checks by hand

Do these once the automatic tests pass, starting with no `expenses.json`.

1. Start the program. It opens with no error. List shows "No expenses yet". (E6, E12)
2. In the menu, choose `9`, then `abc`. An error is shown and the menu returns. (E11)
3. Set the budget to 2000 and add the five made-up expenses. Try the amount `abc` and the date `2026-02-30` on the way. The warning after expense 5 says 150.50 over. (R1, R2, R3, R8)
4. List them. The newest is first and the columns line up. (R4)
5. Ask for the summary of 2026-12. It matches `requirements.md`. (R7)
6. Exit, start again and list. All five are there. (R9)
7. Start adding an expense and press Ctrl+C at the note. Start again and list. There are still five. (E15)
8. Delete ID 99, then ID 4 with `n`, then ID 4 with `y`. Only the last one removes anything. (R5, R6, E5)
9. Exit, replace everything in `expenses.json` with `abc`, and start again. A clear message appears and the file still says `abc`. (E13)

## 7. Build order

1. `tracker.py` with `test_tracker.py`, until the tests pass.
2. `storage.py` with `test_storage.py`.
3. `main.py` with `test_main.py`.
4. The checks by hand.
