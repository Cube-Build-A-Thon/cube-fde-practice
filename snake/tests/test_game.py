import pytest

from game import DOWN, LEFT, RIGHT, UP, Game


def test_new_game_starts_as_designed():  # R1
    g = Game(seed=1)
    assert g.snake == [(15, 15), (14, 15), (13, 15)]
    assert g.direction == RIGHT
    assert g.score == 0
    assert g.status == "playing"
    assert g.food is not None
    assert g.food not in g.snake


def test_step_moves_one_cell():  # R2
    g = Game(seed=1)
    g.food = (0, 0)
    g.step()
    assert g.snake == [(16, 15), (15, 15), (14, 15)]


def test_reverse_press_is_ignored():  # R3
    g = Game(seed=1)
    g.food = (0, 0)
    assert g.turn(LEFT) is False
    g.step()
    assert g.direction == RIGHT
    assert g.snake[0] == (16, 15)


def test_repeating_current_direction_is_ignored():  # R3
    g = Game(seed=1)
    assert g.turn(RIGHT) is False
    assert g.turns == []


def test_up_then_left_turns_in_order():  # R4
    g = Game(seed=1)
    g.food = (0, 0)
    assert g.turn(UP) is True
    assert g.turn(LEFT) is True
    g.step()
    assert g.snake[0] == (15, 14)
    assert g.direction == UP
    g.step()
    assert g.snake[0] == (14, 14)
    assert g.direction == LEFT


def test_second_turn_is_checked_against_first_queued_turn():  # R4
    g = Game(seed=1)
    assert g.turn(UP) is True
    assert g.turn(DOWN) is False  # reverses the queued UP, not the current RIGHT
    assert g.turns == [UP]


def test_extra_turns_are_dropped():  # R4
    g = Game(seed=1)
    assert g.turn(UP) is True
    assert g.turn(LEFT) is True
    assert g.turn(DOWN) is False
    assert g.turns == [UP, LEFT]


def test_eating_grows_and_scores():  # R5
    g = Game(seed=1)
    g.food = (16, 15)
    g.step()
    assert g.snake == [(16, 15), (15, 15), (14, 15), (13, 15)]
    assert g.score == 10
    assert g.status == "playing"
    assert g.food is not None
    assert g.food not in g.snake


def test_food_is_only_placed_on_free_cells():  # R6
    for seed in range(20):
        g = Game(size=10, seed=seed)
        assert g.food not in g.snake


def test_food_goes_to_the_only_free_cell():  # R6
    g = Game(size=4, seed=1)
    free_cells = [(0, 0), (3, 3)]
    g.snake = [(2, 3)] + [
        (x, y) for x in range(4) for y in range(4)
        if (x, y) not in free_cells and (x, y) != (2, 3)
    ]
    g.direction = RIGHT
    g.food = (3, 3)
    g.step()
    assert g.score == 10
    assert g.status == "playing"
    assert g.food == (0, 0)


@pytest.mark.parametrize(
    "score, expected",
    [(0, 8), (40, 8), (50, 9), (100, 10), (600, 20), (700, 20)],
)
def test_speed_rises_with_score(score, expected):  # R7
    g = Game(seed=1)
    g.score = score
    assert g.speed() == expected


@pytest.mark.parametrize(
    "head, direction",
    [
        ((29, 15), RIGHT),
        ((0, 15), LEFT),
        ((15, 0), UP),
        ((15, 29), DOWN),
    ],
)
def test_walls_end_the_game(head, direction):  # R8
    g = Game(seed=1)
    g.snake = [head, (head[0] - direction[0], head[1] - direction[1]),
               (head[0] - 2 * direction[0], head[1] - 2 * direction[1])]
    g.direction = direction
    g.food = (0, 0)
    g.step()
    assert g.status == "over"


def test_hitting_own_body_ends_the_game():  # R9
    g = Game(seed=1)
    g.snake = [(5, 5), (6, 5), (6, 4), (5, 4), (4, 4), (4, 5), (4, 6), (5, 6)]
    g.direction = UP  # next cell is (5, 4), part of the body
    g.food = (0, 0)
    g.step()
    assert g.status == "over"


def test_head_may_enter_the_cell_the_tail_leaves():  # R10
    g = Game(seed=1)
    g.snake = [(5, 5), (4, 5), (4, 6), (5, 6)]
    g.direction = DOWN
    g.food = (0, 0)

    g.step()  # head into (5, 6), where the tail was
    assert g.status == "playing"
    g.turn(LEFT)
    g.step()
    g.turn(UP)
    g.step()
    g.turn(RIGHT)
    g.step()
    assert g.status == "playing"
    assert g.snake == [(5, 5), (4, 5), (4, 6), (5, 6)]


def test_filling_the_board_wins():  # R12, E4
    g = Game(size=4, seed=1)
    g.snake = [(2, 3)] + [
        (x, y) for x in range(4) for y in range(4)
        if (x, y) not in [(3, 3), (2, 3)]
    ]
    g.direction = RIGHT
    g.food = (3, 3)  # the last free cell
    g.step()
    assert g.status == "won"
    assert g.score == 10
    assert g.food is None


def test_pause_freezes_the_game():  # R13
    g = Game(seed=1)
    g.food = (0, 0)
    g.toggle_pause()
    assert g.status == "paused"
    assert g.turn(UP) is False
    g.step()
    assert g.snake[0] == (15, 15)
    assert g.direction == RIGHT
    assert g.turns == []
    g.toggle_pause()
    assert g.status == "playing"
    assert g.direction == RIGHT


def test_restart_only_works_after_game_over_or_win():  # R14
    g = Game(seed=1)
    g.score = 30
    snake_before = list(g.snake)
    g.restart()  # during play: no effect
    assert g.score == 30
    assert g.snake == snake_before

    g.status = "over"
    g.restart()
    assert g.score == 0
    assert g.status == "playing"
    assert g.snake == [(15, 15), (14, 15), (13, 15)]
