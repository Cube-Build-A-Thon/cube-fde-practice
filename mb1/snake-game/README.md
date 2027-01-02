# Snake Game

A small single-player Snake game in Python, drawn with pygame-ce. The snake moves on a 20 by 20 grid, eats food and grows. The game ends when it hits a wall or itself. Your best score is saved between sessions.

## Setup

```
python -m pip install -r requirements.txt
```

This installs `pygame-ce` and `pytest`.

## Run

From this folder:

```
python main.py
```

A window opens with a 3-block snake moving right.

## Controls

| Key | Action |
|---|---|
| Arrow keys | Steer the snake. It cannot reverse into itself |
| P | Pause or resume |
| R | Start a new game after game over |

## Test

From this folder:

```
python -m pytest -q
```

The tests check the game rules and the saved score, without opening a window.

## Files

| File | What it does |
|---|---|
| `main.py` | The window, keys, drawing and timing |
| `game.py` | The rules of the game |
| `storage.py` | Loads and saves the best score |
| `requirements.md` | What the game must do |
| `design.md` | How it is built and how to check it by hand |

The best score is saved to `highscore.txt` next to `main.py`. That file is git-ignored.
