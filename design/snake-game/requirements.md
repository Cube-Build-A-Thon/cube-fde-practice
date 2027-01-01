# Snake Game: Requirements

## Goal

A snake game that runs in a web browser. The player steers a snake around a grid, eats food to grow and score points, and tries to beat their own high score.

## Features

- A 20 x 20 grid with one snake and one piece of food
- Arrow keys to steer, P to pause, R to restart after a game over
- The current score and the best score, always visible
- A snake that speeds up as the score rises
- A best score that is kept after the browser is closed

## Rules

| # | If the player does this | This must happen |
|---|---|---|
| 1 | Presses an arrow key | The snake turns that way on its next move |
| 2 | Presses the opposite direction | Nothing changes: the snake cannot reverse into itself |
| 3 | Eats food | The snake grows by one block and the score goes up by 10 |
| 4 | Eats food | New food appears, never on top of the snake |
| 5 | Reaches 50, 100, 150 and so on | The snake moves a little faster |
| 6 | Hits a wall or the snake's own body | The game over screen shows the final score |
| 7 | Presses R on the game over screen | A new game starts with score 0 |
| 8 | Closes the game and opens it again | The best score is still there |
| 9 | Presses P during the game | The game pauses; pressing P again continues it |

## Details we decided

The brief leaves these open.

- The game waits for an arrow key before the first game starts. After R, it starts at once.
- The snake starts 3 blocks long, in the middle of the grid, facing right.
- The snake moves every 150 ms at first. Each 50 points takes off 10 ms, down to a minimum of 70 ms.
- The best score is saved as soon as it is beaten.

## Error and edge cases

| Situation | What must happen |
|---|---|
| Two arrow keys are pressed very quickly (moving right: up, then left) | The snake still cannot reverse into itself |
| Any other key is pressed | Nothing happens |
| P is pressed on the start or game over screen | Nothing happens |
| R is pressed during a game | Nothing happens, so a game is not lost by accident |
| An arrow key is pressed while paused | Nothing happens |
| The saved best score is missing or is not a valid number | The best score starts at 0 |
| The browser blocks saved data | The game still works, and a message says the best score cannot be saved |
| The snake fills the whole grid | The game ends with a "You win" message |

## How I will check each rule

| Rule | Check |
|---|---|
| 1 | Press each arrow key in turn and watch the snake turn |
| 2 | While moving right, press left: the snake keeps going right. Repeat for the other three directions |
| 3 | Eat one piece of food: the snake is one block longer and the score goes from 0 to 10 |
| 4 | Eat at least 10 pieces of food: new food is always on an empty square |
| 5 | Reach 50 points: the snake is visibly faster |
| 6 | Crash into a wall. In a new game, crash into the body. Both show the final score |
| 7 | Press R on the game over screen: a new game starts and the score is 0 |
| 8 | Set a best score, close the browser, open the game again: the best score is the same |
| 9 | Press P: the snake stops. Press P again: it continues from the same place |

## Not included

Obstacles, golden food, difficulty levels, sound and touch controls.
