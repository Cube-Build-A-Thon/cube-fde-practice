# Snake Game: Design

Based on [requirements.md](requirements.md).

## Language and libraries

HTML, CSS and JavaScript, with no libraries. There is nothing to install: open `index.html` in a browser. The browser also gives us `localStorage`, a small store that keeps the best score after the browser is closed.

## Folder structure

```
mb1/snake-game/
  index.html    the page: score, best score, game board, messages
  style.css     colours and layout
  game.js       all the game rules, drawing and keyboard input
  tests.html    opens in a browser and runs the tests
  tests.js      the tests for game.js
  README.md     what it does, how to run it, what I learned
```

## What the game remembers

| Name | Meaning |
|---|---|
| `snake` | List of squares, head first, such as `{x: 10, y: 10}` |
| `direction` | The way the snake last moved |
| `nextDirection` | The way it will move next, set by the arrow keys |
| `food` | The square the food is on |
| `score`, `best` | Current score and best score |
| `state` | One of `ready`, `playing`, `paused`, `over`, `won` |

## Functions in game.js

| Function | What it does | Rules |
|---|---|---|
| `resetGame()` | Puts the snake, score and food back to the start | 7 |
| `startGame()` | Resets the game and starts moving | 7 |
| `handleKey(event)` | Decides what a key does in the current state | 1, 2, 7, 9 |
| `isOpposite(a, b)` | True if two directions are opposites | 2 |
| `togglePause()` | Stops or continues the game | 9 |
| `scheduleMove()` | Sets the timer for the next move | 5 |
| `moveSnake()` | One step: move, check for a crash, check for food | 3, 6 |
| `hitsWall(square)` and `hitsSnake(square)` | Check for a crash | 6 |
| `placeFood()` | Lists the empty squares and picks one at random | 4 |
| `getDelay()` | Works out the time between moves from the score | 5 |
| `loadBest()` and `saveBest()` | Read and write the best score safely | 8 |
| `draw()` | Draws the board, scores and messages | all |

## Flow

```
Open page -> load best score -> READY
                                  |
                              arrow key
                                  v
              +--------------> PLAYING <---- P ----> PAUSED
              |                   |
              |            every 150 ms or less:
              |                   v
              |          find the next square
              |                   |
              |         wall or body there? -- yes --> GAME OVER
              |                   | no                     |
              |                   v                        |
              |               move head                    |
              |                   |                        |
              |              food there?                   |
              |              /         \                   |
              |            yes          no                 |
              |     grow, score + 10    remove tail        |
              |     place new food          |              |
              |              \             /               |
              |                draw, repeat                |
              |                                            |
              +--------------------- R --------------------+
```

If the snake fills the grid there is no square left for food, so the state becomes `won`. R starts a new game from there too.

## Three choices worth explaining

**Stopping a reverse.** A new key is compared with `direction`, the way the snake *last moved*, not with the last key pressed. Otherwise, pressing up and then left very quickly while moving right would turn the snake back into itself.

**Placing food.** We pick from a list of empty squares. Picking any square and trying again if the snake is there gets slow when the snake is long.

**Changing speed.** Each move schedules the next one with `setTimeout`, using `150 - 10 * (score / 50, rounded down)`, and never less than 70 ms. A fixed `setInterval` would have to be stopped and restarted at every speed change.

## Test plan

Build in this order, and run the game after each step.

| Step | Build | Check |
|---|---|---|
| 1 | Page, board and a still snake | The board and both scores are visible |
| 2 | Movement and arrow keys | Rules 1 and 2, and two quick key presses |
| 3 | Food, growth and score | Rules 3 and 4 |
| 4 | Crashes, game over and restart | Rules 6 and 7 |
| 5 | Speed | Rule 5 |
| 6 | Pause | Rule 9, and P and R in the wrong state |
| 7 | Best score | Rule 8, and a saved value changed to `abc` in the browser tools |

`tests.html` checks the rules automatically, including a full grid, which would take far too long to play by hand. At the end, also play through every rule in `requirements.md` once.
