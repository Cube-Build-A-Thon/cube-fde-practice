"""Window, keys, drawing and timing. The rules live in game.py."""

import argparse
import functools
from pathlib import Path

import pygame

from game import DOWN, LEFT, RIGHT, UP, Game
from highscore import load, save

HIGHSCORE_PATH = Path(__file__).resolve().parent / "highscore.txt"
BOARD_PX = 600   # the board is this many pixels wide, whatever the size
HEADER_PX = 40
FPS = 60

BG = (20, 20, 20)
BOARD_BG = (35, 35, 35)
SNAKE_HEAD = (120, 230, 120)
SNAKE_BODY = (60, 170, 60)
FOOD = (230, 80, 80)
TEXT = (235, 235, 235)

KEY_TURNS = {
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
}


def handle_key(game, key):
    """Send arrows, P and R to the game. Other keys do nothing."""
    if key in KEY_TURNS:
        game.turn(KEY_TURNS[key])
    elif key == pygame.K_p:
        game.toggle_pause()
    elif key == pygame.K_r:
        game.restart()


@functools.lru_cache(maxsize=None)
def _font(size=32):
    return pygame.font.Font(None, size)


def _center_lines(screen, lines, center):
    font = _font()
    total = len(lines) * 36
    top = center[1] - total // 2
    for i, line in enumerate(lines):
        surface = font.render(line, True, TEXT)
        rect = surface.get_rect(center=(center[0], top + i * 36 + 18))
        screen.blit(surface, rect)


def draw(screen, game, best):
    """Draw the board, score, high score and any message."""
    cell = BOARD_PX // game.size
    board = game.size * cell
    screen.fill(BG)
    pygame.draw.rect(screen, BOARD_BG, (0, HEADER_PX, board, board))

    if game.food is not None:
        fx, fy = game.food
        pygame.draw.rect(screen, FOOD, (fx * cell + 2, HEADER_PX + fy * cell + 2, cell - 4, cell - 4))

    for i, (x, y) in enumerate(game.snake):
        color = SNAKE_HEAD if i == 0 else SNAKE_BODY
        pygame.draw.rect(screen, color, (x * cell + 1, HEADER_PX + y * cell + 1, cell - 2, cell - 2))

    header = _font().render(f"Score: {game.score}     High score: {best}", True, TEXT)
    screen.blit(header, (10, HEADER_PX // 2 - header.get_height() // 2))

    center = (board // 2, HEADER_PX + board // 2)
    if game.status == "paused":
        _center_lines(screen, ["Paused", "Press P to resume"], center)
    elif game.status == "over":
        _center_lines(screen, ["Game over", f"Final score: {game.score}", "Press R to play again"], center)
    elif game.status == "won":
        _center_lines(screen, ["You win!", f"Final score: {game.score}", "Press R to play again"], center)


def main():
    parser = argparse.ArgumentParser(description="Snake")
    parser.add_argument("--size", type=int, default=30, help="board width and height in cells (4 to 100)")
    args = parser.parse_args()
    if not 4 <= args.size <= 100:
        parser.error("--size must be from 4 to 100")

    pygame.init()
    game = Game(size=args.size)
    board = game.size * (BOARD_PX // game.size)
    screen = pygame.display.set_mode((board, board + HEADER_PX))
    pygame.display.set_caption("Snake")
    clock = pygame.time.Clock()

    best = load(HIGHSCORE_PATH)
    elapsed = 0.0
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                handle_key(game, event.key)

        dt = clock.tick(FPS) / 1000
        if game.status == "playing":
            elapsed += dt
            if elapsed >= 1 / game.speed():
                elapsed -= 1 / game.speed()
                game.step()
                if game.status in ("over", "won"):
                    save(HIGHSCORE_PATH, game.score)

        best = max(best, game.score)
        draw(screen, game, best)
        pygame.display.flip()

    save(HIGHSCORE_PATH, game.score)
    pygame.quit()


if __name__ == "__main__":
    main()
