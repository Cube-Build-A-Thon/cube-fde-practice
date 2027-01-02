import pytest

from game import (
    DIRECTIONS,
    GRID_SIZE,
    OPPOSITE,
    Game,
    get_speed,
    place_food,
)


def make_game(head=(10, 10), direction="right", food=(0, 0)):
    """A 3-block snake with its head at `head`, the body trailing behind it."""
    dx, dy = DIRECTIONS[direction]
    game = Game()
    game.snake = [head, (head[0] - dx, head[1] - dy), (head[0] - 2 * dx, head[1] - 2 * dy)]
    game.direction = direction
    game.food = food
    return game


@pytest.mark.parametrize(
    "key, start, expected_head",
    [
        ("up", "right", (10, 9)),
        ("down", "right", (10, 11)),
        ("left", "up", (9, 10)),
        ("right", "up", (11, 10)),
    ],
)
def test_each_arrow_moves_head_the_right_way(key, start, expected_head):
    game = make_game(direction=start)
    game.turn(key)
    game.step()
    assert game.snake[0] == expected_head


@pytest.mark.parametrize("direction", list(DIRECTIONS))
def test_opposite_direction_is_ignored(direction):
    game = make_game(direction=direction)
    game.turn(OPPOSITE[direction])
    assert game.next_turns == []
    game.step()
    dx, dy = DIRECTIONS[direction]
    assert game.snake[0] == (10 + dx, 10 + dy)
    assert game.status == "playing"


def test_eating_food_adds_one_block_and_ten_points():
    game = make_game(food=(11, 10))
    assert len(game.snake) == 3
    game.step()
    assert len(game.snake) == 4
    assert game.score == 10
    assert game.food != (11, 10)
    assert game.food not in game.snake


def test_food_is_always_on_an_empty_square_inside_the_grid():
    snake = [(x, y) for x in range(10) for y in range(5)]
    for _ in range(1000):
        x, y = place_food(snake)
        assert (x, y) not in snake
        assert 0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE


@pytest.mark.parametrize(
    "score, speed",
    [(0, 8), (40, 8), (50, 9), (90, 9), (100, 10), (150, 11), (10**6, 20)],
)
def test_speed_rises_with_score_and_caps_at_twenty(score, speed):
    assert get_speed(score) == speed


@pytest.mark.parametrize(
    "head, direction",
    [((0, 10), "left"), ((19, 10), "right"), ((10, 0), "up"), ((10, 19), "down")],
)
def test_hitting_a_wall_ends_the_game_and_keeps_the_score(head, direction):
    game = make_game(head=head, direction=direction)
    game.score = 30
    game.step()
    assert game.status == "over"
    assert game.score == 30


def test_five_block_snake_turning_in_a_tight_square_hits_itself():
    game = make_game()
    # Head at (5,5) moving up; turning right runs into (6,5), which is body.
    game.snake = [(5, 5), (5, 6), (6, 6), (6, 5), (7, 5)]
    game.direction = "up"
    game.turn("right")
    game.step()
    assert game.status == "over"


def test_restart_gives_score_zero_three_blocks_and_keeps_high_score():
    game = make_game()
    game.score = 40
    game.high_score = 120
    game.status = "over"
    game.restart()
    assert game.score == 0
    assert len(game.snake) == 3
    assert game.high_score == 120
    assert game.status == "playing"


def test_step_changes_nothing_while_paused_and_works_after_resuming():
    game = make_game()
    game.toggle_pause()
    before = list(game.snake)
    game.step()
    assert game.snake == before
    game.toggle_pause()
    game.step()
    assert game.snake != before


def test_two_quick_turns_do_not_reverse_the_snake():
    game = make_game()
    game.turn("up")
    game.turn("left")
    assert game.next_turns == ["up", "left"]
    game.step()
    assert game.snake[0] == (10, 9)
    game.step()
    assert game.snake[0] == (9, 9)
    assert game.status == "playing"


def test_restart_does_nothing_while_playing_or_paused():
    game = make_game()
    game.score = 30
    game.restart()
    assert game.score == 30
    game.toggle_pause()
    game.restart()
    assert game.score == 30
    assert game.status == "paused"


def test_turns_are_ignored_while_paused_or_after_game_over():
    game = make_game()
    game.toggle_pause()
    game.turn("up")
    assert game.next_turns == []
    game.toggle_pause()
    game.status = "over"
    game.turn("up")
    assert game.next_turns == []


def test_pause_does_nothing_after_game_over():
    game = make_game()
    game.status = "over"
    game.toggle_pause()
    assert game.status == "over"


def test_four_block_snake_circles_a_two_by_two_square():
    game = make_game()
    game.snake = [(5, 5), (5, 6), (6, 6), (6, 5)]
    game.direction = "up"
    for key in ["right", "down", "left", "up"]:
        game.turn(key)
        game.step()
        assert game.status == "playing"


def test_eating_the_last_food_on_a_full_grid_gives_won():
    empty = (0, 0)
    snake = [(1, 0)] + [
        (x, y)
        for x in range(GRID_SIZE)
        for y in range(GRID_SIZE)
        if (x, y) not in ((0, 0), (1, 0))
    ]
    game = Game()
    game.snake = snake
    game.direction = "left"
    game.food = empty
    game.step()
    assert game.status == "won"
    assert game.food is None
