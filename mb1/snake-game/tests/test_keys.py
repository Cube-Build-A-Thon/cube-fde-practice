import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402

import main  # noqa: E402
from game import Game  # noqa: E402


def test_arrow_keys_turn_the_snake():
    game = Game()
    main.handle_key(game, pygame.K_UP)
    assert game.next_turns == ["up"]
    main.handle_key(game, pygame.K_DOWN)
    assert game.next_turns == ["up"]  # opposite of the queued turn is refused
    game.next_turns.clear()
    main.handle_key(game, pygame.K_LEFT)
    assert game.next_turns == []      # left is opposite of moving right


def test_p_pauses_and_resumes():
    game = Game()
    main.handle_key(game, pygame.K_p)
    assert game.status == "paused"
    main.handle_key(game, pygame.K_p)
    assert game.status == "playing"


def test_r_does_nothing_while_playing_or_paused():
    game = Game()
    game.score = 30
    main.handle_key(game, pygame.K_r)
    assert game.score == 30
    main.handle_key(game, pygame.K_p)
    main.handle_key(game, pygame.K_r)
    assert game.score == 30 and game.status == "paused"


def test_r_restarts_after_game_over():
    game = Game()
    game.score = 40
    game.status = "over"
    main.handle_key(game, pygame.K_r)
    assert game.score == 0 and game.status == "playing"
