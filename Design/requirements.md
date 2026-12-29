# Snake: requirements

## Goal

A keyboard-controlled Snake game in Python, built in a fork of the practice repository. The score rises as the snake eats, the game speeds up, and the high score survives closing the game.

## Setup

- Code lives in a `snake/` folder in the fork, on its own branch. It is not sent as a pull request to the practice repository.
- `pygame` draws the window and reads keys. `pytest` runs the tests.
- Game rules are in a module that does not use `pygame`. Tests can set the board size, snake, food and random seed.

## Features (version 1)

- A 30 × 30 board.
- Arrow key control, food, growth, score and rising speed.
- Pause, game over screen, "You win" screen and restart.
- A high score saved to a local file.

**Later:** obstacles, disappearing golden food, difficulty levels.

## Rules and checks

**Test** means an automated `pytest` test. **Play** means checking by hand in the window.

| ID | Rule | How I will check it |
|---|---|---|
| R1 | A new game has a 3-block snake moving right, head at column 15, row 15 (counting from 0, top left), body to its left. Score is 0 and there is one food. | Test: inspect a new game. |
| R2 | Each step, the snake moves one cell in its direction. | Test: step once and compare positions. |
| R3 | Arrow keys turn the snake. A press that reverses it, or repeats the current direction, is ignored. | Test: moving right, press Left, step; the snake still moves right. |
| R4 | Up to 2 turns are remembered, one used per step. Each is checked against the turn queued before it. Extra presses are dropped. | Test: moving right, press Up then Left; step twice; it goes up, then left. |
| R5 | Eating food grows the snake by 1 block on that step and adds 10 points. | Test: place food ahead, step; length +1, score +10. |
| R6 | New food appears only on a free cell. | Test: leave one free cell, eat, and confirm where food appears. |
| R7 | Speed is 8 moves per second, plus 1 for every 50 points, up to 20. | Test: scores 0, 40, 50, 100, 600 and 700 give 8, 8, 9, 10, 20 and 20. |
| R8 | Moving outside the board ends the game. | Test: step past each of the 4 walls. |
| R9 | Moving the head into the body ends the game. | Test: build a snake about to hit itself, then step. |
| R10 | The head may enter the cell the tail is leaving on the same step. | Test: move a snake in a tight square; the game continues. |
| R11 | The game over screen shows the final score. | Play: hit a wall and compare with the last score shown. |
| R12 | Filling the whole board shows "You win" with the final score. | Test: on a tiny board, eat the last free cell. Play: run a tiny board to see the screen. |
| R13 | P pauses and resumes during play. While paused, nothing moves and arrow keys are ignored. | Test: pause, press an arrow, step, resume; position and direction are unchanged. |
| R14 | R starts a new game from the game over or win screen only. The high score is kept. | Test: press R during play (no effect), then after game over (new game). |
| R15 | The high score is the highest score reached. A lower score does not replace it. | Test: save 100, finish with 50; it stays 100. |
| R16 | The high score is saved at game over, on winning, and when the window is closed. | Play: set a new record, close mid-game, reopen. Repeat after a game over. |

## Error cases

| ID | Case | What should happen | How I will check it |
|---|---|---|---|
| E1 | High score file is missing | High score is 0. | Test: load from an empty folder. |
| E2 | File is empty, not a whole number, or negative | High score is 0 and the game starts. | Test: load `""`, `abc`, `12.5` and `-10`. |
| E3 | File cannot be written | The game keeps running and prints a warning. | Test: point the save at a folder that does not exist. |
| E4 | No free cell for food | No food is placed and the game is won. | Covered by the R12 test. |
| E5 | Any other key is pressed | Nothing happens. | Play: press letters and Space. |

## Done when

- All tests pass with `python -m pytest -q`.
- Every **Play** check has been done once.
- The high score file is listed in `.gitignore`.
