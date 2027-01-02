# Snake game: design

Status: draft for the project owner to review, 30 December 2026.
Based on `requirements.md`. Codes such as R3 and E8 refer to the rules and error cases there.

## 1. Language and libraries

| Choice | What we use | Why |
|---|---|---|
| Language | Python 3.11 or newer | Chosen by the project owner |
| Window, keys and drawing | pygame, installed as `pygame-ce` | The code still says `import pygame`. The original `pygame` package has no ready-made install for Python 3.14 or newer, and `pygame-ce` does |
| Saving the high score | A small text file, `highscore.txt` | Simple, and you can open it to look |
| Tests | `pytest` | Short, easy-to-read tests |

Install both once:

```
python -m pip install pygame-ce pytest
```

If the original `pygame` is already installed, run `python -m pip uninstall pygame` first, because the two clash.

Then, inside `mb1/snake-game/`, play with `python main.py`.

## 2. Folder structure

```
mb1/
└── snake-game/
    ├── requirements.md      what the game must do
    ├── design.md            this file
    ├── requirements.txt     the two packages to install
    ├── main.py              window, keys, drawing and timing
    ├── game.py              the rules of the game
    ├── storage.py           loads and saves the high score
    ├── highscore.txt        made by the game when a high score is set
    └── tests/
        ├── test_game.py     tests for game.py
        └── test_storage.py  tests for storage.py
```

`requirements.txt` is not the same as `requirements.md`: it is the usual Python name for a list of packages.

**The main idea:** `game.py` knows the rules but nothing about the window or keyboard, and it does not import pygame. That lets us test the rules without opening a window.

## 3. The game's data

Everything about the current game is kept in one `Game` object:

| Value | Example | Meaning |
|---|---|---|
| `snake` | `[(10, 10), (9, 10), (8, 10)]` | The squares of the snake, head first |
| `direction` | `"right"` | The way it is moving |
| `next_turns` | `[]` | Turns waiting to happen, 2 at most |
| `food` | `(15, 4)` | The food's square |
| `score` | `0` | Points in this game |
| `high_score` | `120` | Best score so far |
| `status` | `"playing"` | Or `"paused"`, `"over"`, `"won"` |

Each square is `(x, y)`. `x` counts columns from the left and `y` counts rows from the top. Both go from 0 to 19.

## 4. Files and functions

### game.py: the rules

The settings are at the top, so they are easy to change: `GRID_SIZE = 20`, `POINTS_PER_FOOD = 10`, `START_SPEED = 8`, `MAX_SPEED = 20`. The last two and the grid size are assumed values from `requirements.md`.

Two ordinary functions:

| Function | What it does | Covers |
|---|---|---|
| `place_food(snake)` | Lists the empty squares and picks one at random. Returns `None` if there are none | R4, E11 |
| `get_speed(score)` | Returns moves per second: 8, plus 1 for every 50 points, up to 20 | R5 |

And one class, `Game`:

| Method | What it does | Covers |
|---|---|---|
| `Game(high_score)` | Makes a new game: 3-block snake, score 0, moving right | R7 |
| `turn(direction)` | Adds a turn to `next_turns`. Ignores it if the game is not being played, if 2 turns are waiting, or if it is the same as or opposite to the latest direction | R1, R2, E1, E4 |
| `step()` | Moves the snake one square, then handles food, score and crashes. Does nothing unless the status is "playing" | R3, R6, R9, E6, E11 |
| `toggle_pause()` | Switches between "playing" and "paused". Does nothing in any other status | R9, E5 |
| `restart()` | Starts again and keeps the high score, but only if the status is "over" or "won" | R7, E3 |

### storage.py: the high score

| Function | What it does | Covers |
|---|---|---|
| `load_high_score(path)` | Returns the saved number, or 0 if the file is missing, damaged or cannot be read | R8, E7, E8 |
| `save_high_score(path, score)` | Saves the number. If saving fails, the game carries on | R8, E9 |

`path` is passed in so that tests can use a temporary file instead of your real high score.

### main.py: the window

| Function | What it does | Covers |
|---|---|---|
| `handle_key(game, key)` | Arrows call `turn`, P calls `toggle_pause`, R calls `restart`. Other keys do nothing | R1, R7, R9, E2 |
| `draw(screen, font, game)` | Draws the grid, snake, food and scores, plus any "Paused", "Game over" or "You win" message | R6 |
| `main()` | Opens the window and repeats until it is closed: read keys, call `step` when it is time to move, save the high score if it was beaten, draw | R5, E10 |

The window is redrawn 60 times a second so that keys feel quick. The snake moves less often: `main` adds up the time that has passed and calls `step` once every `1000 / get_speed(score)` milliseconds.

`highscore.txt` is always kept next to `main.py`, wherever the game is started from.

## 5. Flow diagram

```
        Start main.py
              |
              v
   Load high score (or 0)
              |
              v
       Make a new game <--------------- press R ------+
              |                                       |
              v                                       |
+----> Wait for the next tick                         |
|             |                                       |
|             v                                       |
|      Turn, then move one square                     |
|             |                                       |
|             v                                       |
|      Hit a wall or itself? ---- yes ---> End screen
|             |                          (final score)
|             no
|             v
|      Ate the food? -- yes --> Grow, score +10,
|             |                 place new food
|             no                      |
|             v                       |
|      Remove the tail square         |
|             |                       |
|             v                       |
+------ Draw the screen <-------------+
```

If there is no empty square left for new food, the player wins and the end screen says "You win".

While the game is paused, it stays at "Wait for the next tick" until P is pressed again.

Key presses can happen at any time. They change the game's data, and the next tick uses it. A tick is one move of the snake.

## 6. Test plan

### Automatic tests

Run `python -m pytest` inside `mb1/snake-game/`. Each test sets up a game, calls a function and checks the result.

**test_game.py**

| Test | Covers |
|---|---|
| Each arrow direction moves the head the right way | R1 |
| The opposite direction is ignored, for all four directions | R2 |
| Eating food adds exactly 1 block and 10 points | R3 |
| Food placed 1,000 times is always on an empty square inside the grid | R4 |
| Speeds at scores 40, 50, 90, 100 and 150 are 8, 9, 9, 10 and 11, and a huge score gives 20 | R5 |
| Hitting each of the four walls ends the game and keeps the score | R6 |
| A 5-block snake turning in a tight square hits itself | R6 |
| Restart gives score 0, 3 blocks, and the same high score | R7 |
| `step()` changes nothing while paused, and works again after resuming | R9 |
| Two quick turns (up, then left, while moving right) do not reverse the snake | E1 |
| Restart does nothing while playing or paused | E3 |
| Turns are ignored while paused or after game over | E4 |
| Pause does nothing after game over | E5 |
| A 4-block snake can circle in a 2 by 2 square | E6 |
| Eating the last food on a full grid gives "won" | E11 |

**test_storage.py**

| Test | Covers |
|---|---|
| A saved score is loaded back | R8 |
| A missing file gives 0 | E7 |
| A file containing "abc" gives 0 | E8 |
| Saving to a place that cannot be written does not cause a crash | E9 |

### Checks by hand

Do these in the game window once the automatic tests pass.

1. Play a game with the arrow keys, then crash. The final score is shown. (R1, R3, R6)
2. Press R. A new game starts with score 0. (R7)
3. Press P, wait 5 seconds, press P again. The snake carries on from the same place. (R9)
4. Reach 50 points. The snake is a little faster. (R5)
5. While playing, press the space bar, numbers and letters other than P. Nothing changes. (E2)
6. Beat the high score, close the window mid-game, and start the game again. The new high score is there. (R8, E10)

## 7. Build order

1. `game.py` with `test_game.py`, until the tests pass.
2. `storage.py` with `test_storage.py`.
3. `main.py`.
4. The checks by hand.
