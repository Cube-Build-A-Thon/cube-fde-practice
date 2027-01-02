import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402

import main  # noqa: E402
from game import Game  # noqa: E402


def snapshot(game):
    return (list(game.snake), game.direction, game.status, game.score, list(game.next_turns))


def test_other_keys_change_nothing():
    game = Game()
    before = snapshot(game)
    for key in [pygame.K_SPACE, pygame.K_1, pygame.K_5, pygame.K_a, pygame.K_z, pygame.K_RETURN]:
        main.handle_key(game, key)
    assert snapshot(game) == before


def test_arrows_are_ignored_after_game_over():
    game = Game()
    game.status = "over"
    main.handle_key(game, pygame.K_UP)
    assert game.next_turns == []
