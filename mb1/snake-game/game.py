"""The rules of the snake game. No window, keyboard or pygame here."""

import random

GRID_SIZE = 20
POINTS_PER_FOOD = 10
START_SPEED = 8
MAX_SPEED = 20
SPEED_STEP_POINTS = 50

DIRECTIONS = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0),
}
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}

START_SNAKE = [(10, 10), (9, 10), (8, 10)]
START_DIRECTION = "right"
MAX_QUEUED_TURNS = 2


def place_food(snake):
    """Pick a random empty square. Returns None if the grid is full."""
    taken = set(snake)
    empty = [
        (x, y)
        for x in range(GRID_SIZE)
        for y in range(GRID_SIZE)
        if (x, y) not in taken
    ]
    if not empty:
        return None
    return random.choice(empty)


def get_speed(score):
    """Moves per second: starts at 8, +1 per 50 points, capped at 20."""
    return min(MAX_SPEED, START_SPEED + score // SPEED_STEP_POINTS)


class Game:
    def __init__(self, high_score=0):
        self.high_score = high_score
        self._reset()

    def _reset(self):
        self.snake = list(START_SNAKE)
        self.direction = START_DIRECTION
        self.next_turns = []
        self.score = 0
        self.status = "playing"
        self.food = place_food(self.snake)

    def turn(self, direction):
        """Queue a turn. Ignored when not playing, when 2 turns are already
        queued, or when it is the same as or opposite to the latest direction."""
        if self.status != "playing" or direction not in DIRECTIONS:
            return
        if len(self.next_turns) >= MAX_QUEUED_TURNS:
            return
        latest = self.next_turns[-1] if self.next_turns else self.direction
        if direction == latest or direction == OPPOSITE[latest]:
            return
        self.next_turns.append(direction)

    def step(self):
        """Move the snake one square, then handle food, score and crashes."""
        if self.status != "playing":
            return
        if self.next_turns:
            self.direction = self.next_turns.pop(0)

        dx, dy = DIRECTIONS[self.direction]
        head_x, head_y = self.snake[0]
        new_head = (head_x + dx, head_y + dy)
        eating = new_head == self.food

        # The tail square is freed on this move unless the snake grows.
        body = self.snake if eating else self.snake[:-1]
        off_grid = not (0 <= new_head[0] < GRID_SIZE and 0 <= new_head[1] < GRID_SIZE)
        if off_grid or new_head in body:
            self.status = "over"
            return

        self.snake.insert(0, new_head)
        if eating:
            self.score += POINTS_PER_FOOD
            self.high_score = max(self.high_score, self.score)
            self.food = place_food(self.snake)
            if self.food is None:
                self.status = "won"
        else:
            self.snake.pop()

    def toggle_pause(self):
        """Switch between playing and paused. Does nothing otherwise."""
        if self.status == "playing":
            self.status = "paused"
        elif self.status == "paused":
            self.status = "playing"

    def restart(self):
        """Start again, keeping the high score. Only after game over or a win."""
        if self.status in ("over", "won"):
            self._reset()
