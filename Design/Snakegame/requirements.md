# Snake game: requirements

Status: draft for vyshu to review, 30 December 2026.
Items marked **(assumed)** were not in the original rules. They are suggested defaults and are easy to change.

## 1. Goal

Build a small, single-player Snake game. A snake moves on a grid, eats food and grows. The game ends when the snake crashes into a wall or itself. The player tries to beat a high score that is remembered between sessions.

It is done when every check in section 6 passes.

## 2. Features

| # | Feature | Covered by |
|---|---|---|
| F1 | Snake that moves by itself and is steered with the arrow keys | R1, R2 |
| F2 | Food, growth and score | R3, R4 |
| F3 | Speed that rises with the score | R5 |
| F4 | Game over screen with the final score, and restart | R6, R7 |
| F5 | Saved high score | R8 |
| F6 | Pause and resume | R9 |

**Controls:** arrow keys steer, P pauses and resumes, R restarts on the game over screen.

**Out of scope (assumed):** sound, touch controls, multiple players, obstacles, difficulty menus, online scores.

## 3. Starting values (assumed)

| Setting | Value |
|---|---|
| Grid | 20 columns by 20 rows |
| Starting snake | 3 blocks, in the middle, moving right |
| Starting speed | 8 moves per second |
| Speed increase | 1 more move per second at each multiple of 50 points |
| Top speed | 20 moves per second, so the game stays playable |

## 4. Rules

| # | When this happens | This must happen |
|---|---|---|
| R1 | The player presses an arrow key | The snake turns that way on its next move |
| R2 | The player presses the opposite direction (moving right, press left) | Nothing changes. The snake cannot reverse into itself |
| R3 | The snake eats food | It grows by one block and the score goes up by 10 |
| R4 | New food appears | It is on an empty grid square, never on top of the snake |
| R5 | The score reaches 50, 100, 150 and so on | The snake moves a little faster |
| R6 | The snake hits a wall or itself | The game stops and a game over screen shows the final score |
| R7 | The player presses R on the game over screen | A new game starts with score 0, the starting snake and the starting speed |
| R8 | The player closes the game and opens it again | The high score is still there |
| R9 | The player presses P during the game | The game pauses. Pressing P again continues from the same position |

**Screen (assumed, because the sketch in the original message was cut off):** the score and high score sit above a bordered grid. "Paused" and "Game over" messages appear over the grid.

```
Score: 30                High score: 120
+--------------------------------------+
|                                      |
|          o o o O                     |
|                          *           |
|                                      |
+--------------------------------------+
  Arrows: move    P: pause
```

## 5. Error and edge cases

All of the behaviour in this section is assumed.

| # | Case | Expected behaviour |
|---|---|---|
| E1 | Two quick turns before the next move (moving right, press up then left) | The snake never reverses. Each turn is applied on its own move, or the extra one is ignored |
| E2 | Any key other than the listed controls is pressed | Nothing happens |
| E3 | R is pressed while playing or paused | Nothing happens, so a game is not lost by accident |
| E4 | An arrow key is pressed while paused or on the game over screen | It is ignored and has no effect after resuming or restarting |
| E5 | P is pressed on the game over screen | Nothing happens |
| E6 | The snake moves into the square its tail is leaving on that same move | This is allowed and is not a crash |
| E7 | No high score is saved yet (first run) | The high score shows 0 |
| E8 | The saved high score is damaged or cannot be read | The high score shows 0 and the game still starts |
| E9 | The high score cannot be saved | The game keeps working and keeps the high score until it is closed |
| E10 | The game is closed mid-game after the high score was beaten | The new high score is kept, because it is saved as soon as it is beaten |
| E11 | The snake fills the whole grid, so there is no room for food | The game ends with a "You win" message and the final score. It does not freeze |

## 6. How to check each rule

"Automatic" checks can be written as tests that set up a position and advance the game one move at a time. "By hand" checks are done by playing.

| Checks | Steps | Pass if | How |
|---|---|---|---|
| R1 | Press up, left, down, then right, waiting for one move after each | The snake turns the matching way each time | Both |
| R2 | While moving right, press left. Repeat for the other three directions | The snake keeps its direction and does not crash | Both |
| R3 | Note the length and score, then eat one food | Length is up by exactly 1 and score by exactly 10 | Both |
| R4 | Place food 1,000 times with a long snake on the grid | Food is never on a snake square and always inside the grid | Automatic |
| R5 | Read the speed at scores 40, 50, 90, 100 and 150 | Speeds are 8, 9, 9, 10 and 11 moves per second. It never passes 20 | Automatic |
| R6 (wall) | Drive into each of the four walls | Game over each time, with the correct final score | Both |
| R6 (itself) | With at least 5 blocks, turn in a tight square | Game over, with the correct final score | Both |
| R7 | Score at least 50, crash, then press R | Score is 0, length is 3, speed is 8, and the high score is unchanged | Both |
| R8 | Set a high score, close the game fully, open it again | The same high score is shown | By hand |
| R9 | Press P, wait 5 seconds, press P again | Nothing moves while paused. Position, direction and score are unchanged on resume | Both |
| E1 | While moving right, press up and left before the next move | The snake does not reverse or crash | Automatic |
| E2 | Press letters, numbers and the space bar while playing | Nothing changes | By hand |
| E3 | Press R while playing, then while paused | The game and score are unchanged | Both |
| E4 | Pause, press up, resume. Then crash, press up, press R | The snake keeps its old direction on resume, and moves right after restart | Both |
| E5 | On the game over screen, press P | The game over screen stays | Both |
| E6 | Steer a 4-block snake round a 2 by 2 square | The snake keeps going without a crash | Automatic |
| E7 | Delete the saved high score, then open the game | High score shows 0 | Both |
| E8 | Replace the saved high score with the text "abc", then open the game | The game starts and high score shows 0 | Both |
| E9 | Block saving, then beat the high score | No crash, and the new high score is shown | Automatic |
| E10 | Beat the high score, close mid-game, open again | The new high score is shown | By hand |
| E11 | Set up a grid with one empty square holding food, then eat it | "You win" and the final score appear, with no freeze | Automatic |

## 7. Open questions

1. **Technology:** Python (pygame) or HTML + CSS + JavaScript? The rules above are the same for both. Only the place where the high score is saved changes: a small file for Python, or browser storage for HTML.
2. **Starting values:** are the defaults in section 3 fine, or does the assignment set its own?
3. **Screen:** the sketch was cut off after its first line. If it shows anything different from section 4, the layout should follow the original sketch.
4. **Repository:** none is connected to the project, so this document assumes a start from scratch.
