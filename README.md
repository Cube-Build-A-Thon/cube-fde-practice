# Stock rules: a practice repository

Practice code for lesson S02. A tiny module of stock rules for an online seller, on made-up numbers. Nothing here is real work or a real seller.

## Run the tests

```
python -m venv .venv
source .venv/Scripts/activate     # Git Bash on Windows; .venv\Scripts\Activate.ps1 in PowerShell; source .venv/bin/activate on macOS and Linux
python -m pip install -r requirements.txt
python -m pytest -q
```

## What is here

| File | What it does |
|---|---|
| `stock.py` | `days_of_cover`: how long the stock lasts. `needs_reorder`: whether to order more now |
| `tests/test_stock.py` | The tests that say what those functions promise |

## Features you can add in S02

Pick one. Each is small enough for one session. The examples are for your tests; add your own cases too.

1. **How much to order.** `reorder_quantity(on_hand, daily_units, lead_time_days, cover_days)`: the units to order now so that, when the order arrives, there is stock for `cover_days` more days. That is `daily_units * (lead_time_days + cover_days) - on_hand`, rounded up to a whole unit, and never below 0. Example: 100 on hand, 5 a day, 14 days of lead time, 30 days of cover: order 120.
2. **Several warehouses.** `total_days_of_cover(stock_by_warehouse, daily_units)`: `days_of_cover` over the total of a dict of warehouse name to units on hand. Same errors as `days_of_cover`; an empty dict means 0 units. Example: `{"north": 60, "south": 40}` at 5 a day: 20.0 days.
3. **Order by when.** `reorder_by(on_hand, daily_units, lead_time_days, today, safety_days=7)`: the last date (a `datetime.date`) on which an order still arrives in time. That is `today` plus `days_of_cover - lead_time_days - safety_days` days, rounded down to whole days. If that date is before `today`, return `today`. Same errors as `needs_reorder`. Example: 150 on hand, 5 a day (30 days of cover), 14 days of lead time, 7 safety days, today 2026-12-15: 2026-12-24.
