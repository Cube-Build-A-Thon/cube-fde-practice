"""Saves and loads the high score as a plain number in a text file."""


def load_high_score(path):
    """Return the saved high score, or 0 if the file is missing, damaged or unreadable."""
    try:
        with open(path, encoding="utf-8") as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        return 0


def save_high_score(path, score):
    """Save the high score. If the file cannot be written, the game carries on."""
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(str(score))
    except OSError:
        pass
