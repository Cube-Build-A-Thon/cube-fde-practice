
import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Screen settings
WIDTH = 600
HEIGHT = 400
CELL_SIZE = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

clock = pygame.time.Clock()

# Colors
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 180, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)

# Fonts
font = pygame.font.SysFont("Arial", 25)
big_font = pygame.font.SysFont("Arial", 40)


def create_food(snake):
    while True:
        food = (
            random.randrange(0, WIDTH, CELL_SIZE),
            random.randrange(0, HEIGHT, CELL_SIZE)
        )
        if food not in snake:
            return food


def draw_text(text, color, x, y, selected_font=font):
    message = selected_font.render(text, True, color)
    screen.blit(message, (x, y))


def reset_game():
    snake = [(100, 100), (80, 100), (60, 100)]
    direction = (CELL_SIZE, 0)
    food = create_food(snake)
    score = 0
    return snake, direction, food, score


# Start game
snake, direction, food, score = reset_game()

running = True
game_over = False

# Main game loop
while running:

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_UP and direction != (0, CELL_SIZE):
                direction = (0, -CELL_SIZE)

            elif event.key == pygame.K_DOWN and direction != (0, -CELL_SIZE):
                direction = (0, CELL_SIZE)

            elif event.key == pygame.K_LEFT and direction != (CELL_SIZE, 0):
                direction = (-CELL_SIZE, 0)

            elif event.key == pygame.K_RIGHT and direction != (-CELL_SIZE, 0):
                direction = (CELL_SIZE, 0)

            # Restart game
            elif event.key == pygame.K_r and game_over:
                snake, direction, food, score = reset_game()
                game_over = False

    if not game_over:

        # Move snake
        new_head = (
            snake[0][0] + direction[0],
            snake[0][1] + direction[1]
        )

        snake.insert(0, new_head)

        # Check food collision
        if new_head == food:
            score += 10
            food = create_food(snake)
        else:
            snake.pop()

        # Check wall collision
        if (
            new_head[0] < 0 or
            new_head[0] >= WIDTH or
            new_head[1] < 0 or
            new_head[1] >= HEIGHT
        ):
            game_over = True

        # Check snake collision
        if new_head in snake[1:]:
            game_over = True

    # Draw background
    screen.fill(BLACK)

    # Draw snake
    for index, segment in enumerate(snake):
        color = GREEN if index == 0 else DARK_GREEN
        pygame.draw.rect(
            screen,
            color,
            (segment[0], segment[1], CELL_SIZE, CELL_SIZE)
        )

    # Draw food
    pygame.draw.rect(
        screen,
        RED,
        (food[0], food[1], CELL_SIZE, CELL_SIZE)
    )

    # Display score
    draw_text("Score: " + str(score), WHITE, 10, 10)

    # Game over screen
    if game_over:
        draw_text(
            "GAME OVER",
            RED,
            190,
            150,
            big_font
        )

        draw_text(
            "Press R to Restart",
            WHITE,
            190,
            210
        )

    # Update display
    pygame.display.update()

    # Control snake speed
    clock.tick(10)

# Close pygame
pygame.quit()
sys.exit()
