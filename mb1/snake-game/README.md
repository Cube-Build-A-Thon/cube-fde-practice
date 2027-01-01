# Snake Game

A snake game that runs in the browser. Steer the snake, eat food to grow, and beat your best score.

## Run it

There is nothing to install. Open `index.html` in Chrome, Edge or Firefox (double-click it in your file explorer).

| Key | What it does |
|---|---|
| Arrow keys | Start the game and steer |
| P | Pause and continue |
| R | Play again after a game over |

Each piece of food is worth 10 points. The snake speeds up every 50 points. Your best score is saved in your browser.

## Test it

Open `tests.html` in a browser. It checks the rules against the real `game.js` and shows how many tests passed.

## Files

| File | What it is |
|---|---|
| `index.html` | The page |
| `style.css` | Colours and layout |
| `game.js` | The rules, keyboard input and drawing |
| `tests.html`, `tests.js` | The tests |

The plan is in `Design/snake-game/`.

## What I learned

- **Game loop:** each move sets a timer for the next one, so the snake can speed up as the score rises.
- **Keyboard input:** a new direction has to be compared with the snake's last move, not the last key pressed. Otherwise two quick keys can turn the snake back into itself.
- **Collisions:** the tail's square is safe to move into, because the tail leaves it in the same step.
- **Saving data:** `localStorage` keeps the best score after the browser closes, but the saved value has to be checked before it is used.
