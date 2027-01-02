"""The window, keys, drawing and timing. The rules live in game.py."""

import os

import pygame

from game import GRID_SIZE, Game, get_speed
from storage import load_high_score, save_high_score

CELL = 24
HEADER = 40
FOOTER = 36
BOARD = GRID_SIZE * CELL
WIDTH = BOARD
HEIGHT = HEADER + BOARD + FOOTER
FPS = 60

# highscore.txt always sits next to main.py, wherever the game is started from.
HERE = os.path.dirname(os.path.abspath(__file__))
HIGHSCORE_PATH = os.path.join(HERE, "highscore.txt")

KEY_DIRECTIONS = {
    pygame.K_UP: "up",
    pygame.K_DOWN: "down",
    pygame.K_LEFT: "left",
    pygame.K_RIGHT: "right",
}

BACKGROUND = (20, 20, 20)
GRID_LINE = (40, 40, 40)
BORDER = (200, 200, 200)
SNAKE = (80, 200, 120)
SNAKE_HEAD = (150, 240, 170)
FOOD = (230, 80, 80)
TEXT = (235, 235, 235)
DIM = (150, 150, 150)


def handle_key(game, key):
    """Arrows steer, P pauses, R restarts. Any other key does nothing."""
    if key in KEY_DIRECTIONS:
        game.turn(KEY_DIRECTIONS[key])
    elif key == pygame.K_p:
        game.toggle_pause()
    elif key == pygame.K_r:
        game.restart()


def draw(screen, font, game):
    """Draw the scores, grid, snake, food and any status message."""
    screen.fill(BACKGROUND)

    score_text = font.render(f"Score: {game.score}", True, TEXT)
    screen.blit(score_text, (10, 10))
    high_text = font.render(f"High score: {game.high_score}", True, TEXT)
    screen.blit(high_text, (WIDTH - high_text.get_width() - 10, 10))

    board_rect = pygame.Rect(0, HEADER, BOARD, BOARD)
    for i in range(1, GRID_SIZE):
        pygame.draw.line(screen, GRID_LINE, (i * CELL, HEADER), (i * CELL, HEADER + BOARD))
        pygame.draw.line(screen, GRID_LINE, (0, HEADER + i * CELL), (BOARD, HEADER + i * CELL))
    pygame.draw.rect(screen, BORDER, board_rect, 2)

    def square_rect(x, y):
        return pygame.Rect(x * CELL + 1, HEADER + y * CELL + 1, CELL - 2, CELL - 2)

    if game.food is not None:
        fx, fy = game.food
        pygame.draw.circle(screen, FOOD, square_rect(fx, fy).center, CELL // 2 - 2)
    for i, (x, y) in enumerate(game.snake):
        pygame.draw.rect(screen, SNAKE_HEAD if i == 0 else SNAKE, square_rect(x, y))

    if game.status != "playing":
        overlay = pygame.Surface((BOARD, BOARD), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, HEADER))
        messages = {
            "paused": ["Paused"],
            "over": ["Game over", f"Final score: {game.score}"],
            "won": ["You win", f"Final score: {game.score}"],
        }[game.status]
        for line_no, line in enumerate(messages):
            text = font.render(line, True, TEXT)
            y = HEADER + BOARD // 2 - 20 + line_no * 36
            screen.blit(text, (BOARD // 2 - text.get_width() // 2, y))

    hint = font.render("Arrows: move    P: pause    R: restart", True, DIM)
    screen.blit(hint, (10, HEADER + BOARD + 8))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake")
    font = pygame.font.SysFont(None, 28)
    clock = pygame.time.Clock()

    saved_high = load_high_score(HIGHSCORE_PATH)
    game = Game(high_score=saved_high)
    elapsed = 0  # milliseconds since the last move

    running = True
    while running:
        dt = clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                handle_key(game, event.key)
                if event.key == pygame.K_r:
                    elapsed = 0

        if game.status == "playing":
            elapsed += dt
            interval = 1000 / get_speed(game.score)
            if elapsed >= interval:
                elapsed -= interval
                game.step()

        if game.high_score > saved_high:
            save_high_score(HIGHSCORE_PATH, game.high_score)
            saved_high = game.high_score

        draw(screen, font, game)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
