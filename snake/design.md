# Snake: design

## Language and libraries

- **Python 3**
- **pygame**: window, drawing and keys
- **pytest**: tests
- From Python itself: `random` (food), `pathlib` (high score file)

## Folder structure

```
snake/
├── main.py             # window, keys, drawing, timing
├── game.py             # game rules (no pygame)
├── highscore.py        # load and save the high score
├── tests/
│   ├── test_game.py
│   └── test_highscore.py
├── requirements.txt    # pygame, pytest
├── requirements.md
├── design.md
└── .gitignore          # highscore.txt
```

## Files and functions

A position is `(column, row)`, counted from 0 at the top left. The snake is a list of positions, **head first**.

### game.py

One class, `Game`, holds: `size`, `snake`, `direction`, `turns` (up to 2), `food`, `score`, `status` and a random generator. `status` is `"playing"`, `"paused"`, `"over"` or `"won"`.

| Function | What it does |
|---|---|
| `Game(size=30, seed=None)` | Sets up a new game |
| `turn(direction)` | Queues a turn, if playing and the turn is allowed |
| `step()` | If playing: moves once, then handles collision, food and winning |
| `place_food()` | Picks a random free cell, or `None` if there is none |
| `toggle_pause()` | Switches between playing and paused |
| `restart()` | Starts again, only from `"over"` or `"won"` |
| `speed()` | Returns `min(8 + score // 50, 20)` |

### highscore.py

| Function | What it does |
|---|---|
| `load(path)` | Returns the saved score, or 0 if the file is missing or bad |
| `save(path, score)` | Writes the score only if it beats the saved one. Prints a warning if writing fails |

The file is `snake/highscore.txt`.

### main.py

| Function | What it does |
|---|---|
| `main()` | Runs the loop: read keys, step when it is time, draw |
| `handle_key(game, key)` | Sends arrows, P and R to the game. Ignores other keys |
| `draw(screen, game, best)` | Draws the board, score, high score and any message |

The loop runs 60 times a second, so keys respond quickly. The snake steps only when `1 / game.speed()` seconds have passed.

`python main.py --size 4` starts a tiny board, for checking the win screen.

## Flow

```mermaid
flowchart TD
    A[Start: load high score, new game] --> B[Read keys]
    B --> C{Window closed?}
    C -- Yes --> D[Save high score and quit]
    C -- No --> E{Playing and time to step?}
    E -- Yes --> F[Step the snake]
    F --> G{Game over or won?}
    G -- Yes --> H[Save high score]
    G -- No --> I[Draw screen]
    H --> I
    E -- No --> I
    I --> B
```

## Test plan

Run from inside `snake/`:

```
python -m pytest -q
```

### Automated tests

| File | Tests | Covers |
|---|---|---|
| `test_game.py` | New game, moving | R1, R2 |
| | Turning and queued turns | R3, R4 |
| | Eating, food placement, speed | R5, R6, R7 |
| | Walls, self, tail cell | R8, R9, R10 |
| | Winning with no free cell | R12, E4 |
| | Pause and restart | R13, R14 |
| `test_highscore.py` | Keeps the highest score | R15 |
| | Missing, bad and unwritable file | E1, E2, E3 |

Tests set the snake and food by hand, so results do not depend on chance. File tests use pytest's `tmp_path`, so your real high score is safe.

### Checks by playing

| Check | Covers |
|---|---|
| Hit a wall and compare the final score | R11 |
| Run with `--size 4` and fill the board | R12 |
| Set a record, close mid-game, reopen. Repeat after a game over | R16 |
| Press letters and Space | E5 |

## Build order

1. `game.py` with its tests
2. `highscore.py` with its tests
3. `main.py`, then the checks by playing
