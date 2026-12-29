"""Snake game rules. No pygame here, so the tests run without a window.

A position is (column, row), counted from 0 at the top left.
The snake is a list of positions, head first.
"""

import random

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

POINTS_PER_FOOD = 10
MAX_QUEUED_TURNS = 2


def _opposite(a, b):
    return a[0] == -b[0] and a[1] == -b[1]


class Game:
    def __init__(self, size=30, seed=None):
        if size < 4:
            raise ValueError("size must be at least 4 so the snake fits")
        self.size = size
        self.rng = random.Random(seed)
        self._reset()

    def _reset(self):
        mid = self.size // 2
        self.snake = [(mid, mid), (mid - 1, mid), (mid - 2, mid)]
        self.direction = RIGHT
        self.turns = []
        self.score = 0
        self.status = "playing"
        self.food = None
        self.place_food()

    def turn(self, direction):
        """Queue a turn. Returns True if it was queued."""
        if self.status != "playing":
            return False
        if len(self.turns) >= MAX_QUEUED_TURNS:
            return False
        last = self.turns[-1] if self.turns else self.direction
        if direction == last or _opposite(direction, last):
            return False
        self.turns.append(direction)
        return True

    def step(self):
        """Move the snake one cell, then handle collision, food and winning."""
        if self.status != "playing":
            return
        if self.turns:
            self.direction = self.turns.pop(0)

        dx, dy = self.direction
        hx, hy = self.snake[0]
        head = (hx + dx, hy + dy)
        x, y = head
        if not (0 <= x < self.size and 0 <= y < self.size):
            self.status = "over"
            return

        eats = head == self.food
        # When the snake is not growing, its tail cell is free this step.
        body = self.snake if eats else self.snake[:-1]
        if head in body:
            self.status = "over"
            return

        self.snake.insert(0, head)
        if not eats:
            self.snake.pop()
            return

        self.score += POINTS_PER_FOOD
        if self.place_food() is None:
            self.status = "won"

    def place_food(self):
        """Put food on a random free cell. Sets and returns it, or None if the board is full."""
        taken = set(self.snake)
        free = [
            (x, y)
            for x in range(self.size)
            for y in range(self.size)
            if (x, y) not in taken
        ]
        self.food = self.rng.choice(free) if free else None
        return self.food

    def toggle_pause(self):
        if self.status == "playing":
            self.status = "paused"
        elif self.status == "paused":
            self.status = "playing"

    def restart(self):
        """Start again, but only from the game over or win screen."""
        if self.status in ("over", "won"):
            self._reset()

    def speed(self):
        """Moves per second: 8, plus 1 per 50 points, up to 20."""
        return min(8 + self.score // 50, 20)
