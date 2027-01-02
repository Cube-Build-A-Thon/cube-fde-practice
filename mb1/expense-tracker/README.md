# Expense Tracker

A small command-line program that records what you spend and shows where the money goes. It uses made-up data only and runs on one computer.

## Setup

```
python -m pip install -r requirements.txt
```

This installs `pytest`, the only package needed.

## Run

From this folder:

```
python main.py
```

The menu stays open until you choose 6 (Exit). Expenses are saved to `expenses.json` next to `main.py`.

### Commands

You can also run one command and exit:

```
python main.py add 2026-12-29 250 Food lunch
python main.py summary 2026-12
```

`add` takes a date, an amount, a category and an optional note. `summary` takes a month; it defaults to the current month.

## Test

From this folder:

```
python -m pytest -q
```

The tests use temporary files, so your real `expenses.json` is never touched.

## Files

| File | What it does |
|---|---|
| `main.py` | The menu, questions and messages |
| `tracker.py` | The rules: checking input, adding, deleting, summaries and the budget warning |
| `storage.py` | Loads and saves `expenses.json` |
| `requirements.md` | What the program must do |
| `design.md` | How it is built and how to check it by hand |
