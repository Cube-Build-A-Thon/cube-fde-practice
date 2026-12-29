"""Load and save the high score in a small text file."""

from pathlib import Path


def load(path):
    """Return the saved score, or 0 if the file is missing or not a whole number >= 0."""
    try:
        score = int(Path(path).read_text().strip())
    except (OSError, ValueError):
        return 0
    return score if score >= 0 else 0


def save(path, score):
    """Write the score only if it beats the saved one. Warn, don't crash, if writing fails."""
    if score <= load(path):
        return
    try:
        Path(path).write_text(str(score))
    except OSError as error:
        print(f"Warning: could not save the high score to {path}: {error}")
