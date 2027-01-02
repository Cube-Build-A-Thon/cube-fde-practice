# Expense Tracker: requirements

Status: draft for the project owner to review, 31 December 2026.
Items marked **(assumed)** were not in the original rules. They are suggested defaults and are easy to change.

## 1. Goal

Build a small Python program for the command line that records what you spend and shows where the money goes. It is for one person, runs on one computer and uses made-up data only.

It is done when every check in section 7 passes.

## 2. Features

| # | Feature | Covered by |
|---|---|---|
| F1 | Add an expense with a date, amount, category and note | R1, R2, R3 |
| F2 | List all expenses in a table | R4 |
| F3 | Delete an expense using its ID | R5, R6 |
| F4 | Monthly summary by category | R7 |
| F5 | Monthly budget with a warning | R8 |
| F6 | Expenses kept between runs | R9 |

**Out of scope (assumed):** editing an expense, income, several currencies, repeating expenses, charts, several users, bank connections.

## 3. How it looks and what you enter

The program shows a menu and stays open until you choose Exit (chosen by the project owner). The single monthly budget was also chosen by the project owner. The other details in this section are **(assumed)**.

```
Expense Tracker
1. Add an expense
2. List expenses
3. Delete an expense
4. Monthly summary
5. Set monthly budget
6. Exit
Choose 1-6:
```

| Value | What is accepted |
|---|---|
| Date | A real date written exactly as YYYY-MM-DD. Press Enter for today. Past and future dates are both allowed |
| Amount | A number above 0 with up to 2 decimal places, such as `350` or `350.50`. No commas or currency symbols |
| Category | One from this list: Food, Transport, Bills, Shopping, Health, Fun, Other **(assumed)** |
| Note | Any text. It may be left empty |
| Month | A real month written as YYYY-MM. Press Enter for the current month |
| Budget | Same rules as an amount. One budget covers all categories and applies to every month until you change it |

Amounts are shown with 2 decimal places and no currency symbol.

## 4. Rules

R1 to R9 are the rules from the original request. The details under each are in sections 3 and 5.

| # | When this happens | This must happen |
|---|---|---|
| R1 | You add an expense (date, amount, category, note) | It is saved and gets its own ID |
| R2 | You enter an amount of 0, a negative number or text | A clear error is shown and nothing is saved |
| R3 | You enter a date that does not exist, such as 2026-02-30 | A clear error shows the right format, and nothing is saved |
| R4 | You list expenses | A neat table is shown, newest date first |
| R5 | You delete using an ID | That one expense is removed, after you confirm |
| R6 | You delete an ID that does not exist | The message says it was not found |
| R7 | You ask for a monthly summary | The total for each category and the grand total are shown |
| R8 | You spend more than the monthly budget you set | A warning shows how much you are over |
| R9 | You close and reopen the program | All expenses are still there |

**Details that make the rules exact (assumed):**

- **IDs (R1):** whole numbers starting at 1. A deleted ID is never used again.
- **After an error (R2, R3):** the program asks for that value again.
- **Same date (R4):** the higher ID, which was added later, comes first.
- **Confirming (R5):** the expense is shown first. Only `y` or `yes` deletes it. Anything else keeps it.
- **Summary (R7):** only categories with spending that month are shown, largest total first.
- **Budget (R8):** the expense is still saved. The warning compares the budget with the total for the month of the expense's date. It appears after adding an expense and in that month's summary.
- **Storage (R9):** a JSON file, `expenses.json`, kept next to the program. It holds the expenses, the budget and the next ID, and is saved after every change.

**Example messages (assumed wording):**

```
Error: the amount must be a number above 0, such as 350.50.
Error: 2026-02-30 is not a real date. Use YYYY-MM-DD, such as 2026-02-28.
Expense 9 was not found.
Warning: you are 150.50 over your budget of 2000.00 for 2026-12.
```

## 5. Error and edge cases

R2, R3 and R6 above are the error cases from the original request. The ones below are assumed.

| # | Case | Expected behaviour |
|---|---|---|
| E1 | The amount is empty, has more than 2 decimal places, or is something like `1,200`, `nan` or `1e5` | The R2 error; nothing is saved |
| E2 | The date is real but in another format, such as `05/12/2026` or `2026-2-3` | The R3 error with the right format; nothing is saved |
| E3 | The category is not in the list | An error shows the list; nothing is saved |
| E4 | The ID to delete is not a whole number, such as `abc` | An error asks for a number; nothing is deleted |
| E5 | You answer anything other than yes when confirming a delete | The expense is kept, and the program says so |
| E6 | There are no expenses to list, or none in the chosen month | "No expenses yet" or "No expenses in 2026-10", not an empty table |
| E7 | The month is not real or is in the wrong format, such as `2026-13` | A clear error shows the format YYYY-MM |
| E8 | The budget is 0, negative or text | An error like R2; the old budget stays |
| E9 | No budget has been set | No warning, and everything else works |
| E10 | Spending is exactly equal to the budget | No warning, because you are not over |
| E11 | The menu choice is not 1 to 6 | An error, and the menu is shown again |
| E12 | The data file does not exist (first run) | The program starts with no expenses |
| E13 | The data file is damaged | A clear message is shown and the program stops. The file is not changed or overwritten |
| E14 | The data file cannot be saved | A clear error says the change was not saved |
| E15 | You press Ctrl+C while entering an expense | The program closes without a long error, and the unfinished expense is not saved |
| E16 | A note is very long | The table shortens it with `...`, and the full note stays saved |

## 6. Made-up data for the checks

Start with an empty file and add these in order, so that they get IDs 1 to 5.

| ID | Date | Amount | Category | Note |
|---|---|---|---|---|
| 1 | 2026-11-28 | 450.00 | Food | Groceries |
| 2 | 2026-12-01 | 1200.00 | Bills | Electricity |
| 3 | 2026-12-05 | 350.50 | Food | Groceries |
| 4 | 2026-12-05 | 120.00 | Transport | Bus pass |
| 5 | 2026-12-12 | 480.00 | Fun | Cinema and dinner |

Expected summary for 2026-12:

```
Bills        1200.00
Fun           480.00
Food          350.50
Transport     120.00
--------------------
Total        2150.50
```

## 7. How to check each rule

"Automatic" checks can be written as `pytest` tests that use a temporary file, never your real data. "By hand" checks are done by using the program. Unless a step says otherwise, start each check with the data in section 6 and no budget.

| Check | Steps | Pass if | How |
|---|---|---|---|
| R1 | Start empty and add the five expenses | All five are saved with IDs 1 to 5 and the values you entered | Both |
| R1 (IDs) | Delete ID 5, then add another expense | The new expense gets ID 6, not 5 | Automatic |
| R2 | Try the amounts `0`, `-50` and `abc` | An error each time, and there are still 5 expenses | Both |
| R3 | Try the date `2026-02-30` | The error shows YYYY-MM-DD, and there are still 5 expenses | Both |
| R4 | List expenses | The IDs appear in the order 5, 4, 3, 2, 1, and the columns line up | Order: automatic. Look: by hand |
| R5 | Delete ID 4 and answer `y` | Only ID 4 is gone. The other four are unchanged | Both |
| R6 | Delete ID 99 | The message says 99 was not found, and there are still 5 expenses | Both |
| R7 | Ask for the summary of 2026-12 | It matches section 6. The November expense is not counted | Both |
| R8 | Add expenses 1 to 4, set the budget to 2000, then add expense 5 | No warning before expense 5. Then the warning says 150.50 over, and expense 5 is saved | Both |
| R9 | Set a budget, exit, start the program again and list | All 5 expenses and the budget are still there | Both |
| E1 | Try the amounts empty, `10.555`, `1,200`, `nan` and `1e5` | An error each time, and nothing is saved | Automatic |
| E2 | Try the dates `05/12/2026` and `2026-2-3` | The error shows YYYY-MM-DD each time, and nothing is saved | Automatic |
| E3 | Try the category `Fod` | The error shows the list, and nothing is saved | Automatic |
| E4 | Delete the ID `abc` | An error, and there are still 5 expenses | Automatic |
| E5 | Delete ID 4 and answer `n`, then again and just press Enter | ID 4 is still there both times | Both |
| E6 | List with no expenses. With the data, ask for the summary of 2026-10 | The matching "No expenses" message each time | Both |
| E7 | Ask for the summary of `2026-13` | The error shows YYYY-MM | Automatic |
| E8 | Set the budget to 2000, then try `0`, `-1` and `abc` | An error each time, and the budget is still 2000 | Automatic |
| E9 | With no budget, add an expense of 99999 | It is saved with no warning | Automatic |
| E10 | Set the budget to 2150.50 and view the 2026-12 summary. Then add 0.01 in December | No warning at first, then a warning that says 0.01 over | Automatic |
| E11 | Choose `9`, then `abc`, in the menu | An error, and the menu returns each time | By hand |
| E12 | Remove the data file, then start the program | It starts with no expenses and no error | Both |
| E13 | Replace the file's content with `abc`, then start the program | A clear message, and the file still contains `abc` | Both |
| E14 | Block saving, then add an expense | The error says it was not saved, and the old file is unchanged | Automatic |
| E15 | Start adding an expense and press Ctrl+C at the note. Reopen and list | There are still 5 expenses | By hand |
| E16 | Add an expense with a 200-character note, then list | The table still lines up, and the saved note has all 200 characters | Automatic |

## 8. Decisions

| Question | Answer | Who decided |
|---|---|---|
| How is the program used? | A menu that stays open | Project owner, 31 December 2026 |
| What does the budget cover? | One budget for all spending, the same every month until changed | Project owner, 31 December 2026 |
| How do categories work? | A fixed list: Food, Transport, Bills, Shopping, Health, Fun, Other | **Assumed.** The project owner can change this. Typing any category would change section 3, E3 and its check |
