"""Stock rules for one product in one warehouse. Quantities are whole units; days are calendar days."""


def days_of_cover(on_hand: int, daily_units: float) -> float:
    """How many days the stock on hand lasts at the current rate of sale."""
    if on_hand < 0:
        raise ValueError("on_hand cannot be negative")
    if daily_units <= 0:
        raise ValueError("daily_units must be positive")
    return on_hand / daily_units


def needs_reorder(on_hand: int, daily_units: float, lead_time_days: int, safety_days: int = 7) -> bool:
    """True when the stock runs out before a new order could arrive, plus a safety margin."""
    if lead_time_days < 0 or safety_days < 0:
        raise ValueError("days cannot be negative")
    return days_of_cover(on_hand, daily_units) < lead_time_days + safety_days
