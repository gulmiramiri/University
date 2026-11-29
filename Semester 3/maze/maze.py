import pygame

pygame.init()

# Settings
CELL = 50
WIDTH = 600
HEIGHT = 450

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Maze Escape")

# Colors
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
BLUE = (30, 144, 255)
GREEN = (0, 200, 80)

# Maze map
# 1 = Wall
# 0 = Path
# 2 = Exit

maze = [
    [1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,1,0,0,0,0,0,0,1],
    [1,1,1,0,1,0,1,1,1,1,0,1],
    [1,0,0,0,0,0,1,0,0,0,0,1],
    [1,0,1,1,1,1,1,0,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,0,1,1,1,1,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,2,1],
    [1,1,1,1,1,1,1,1,1,1,1,1]
]

# Player position
player_x = 1
player_y = 1

font = pygame.font.SysFont("Arial", 40)
clock = pygame.time.Clock()

running = True
won = False

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            # Restart game
            if event.key == pygame.K_r:
                player_x = 1
                player_y = 1
                won = False

            if not won:

                new_x = player_x
                new_y = player_y

                if event.key == pygame.K_UP:
                    new_y -= 1

                elif event.key == pygame.K_DOWN:
                    new_y += 1

                elif event.key == pygame.K_LEFT:
                    new_x -= 1

                elif event.key == pygame.K_RIGHT:
                    new_x += 1

                # Check collision with walls
                if maze[new_y][new_x] != 1:
                    player_x = new_x
                    player_y = new_y

                # Check winning condition
                if maze[player_y][player_x] == 2:
                    won = True

    screen.fill(WHITE)

    # Draw maze
    for row in range(len(maze)):
        for col in range(len(maze[row])):

            x = col * CELL
            y = row * CELL

            if maze[row][col] == 1:
                pygame.draw.rect(
                    screen, BLACK,
                    (x, y, CELL, CELL)
                )

            elif maze[row][col] == 2:
                pygame.draw.rect(
                    screen, GREEN,
                    (x, y, CELL, CELL)
                )

    # Draw player
    pygame.draw.rect(
        screen, BLUE,
        (player_x * CELL + 5,
         player_y * CELL + 5,
         CELL - 10,
         CELL - 10)
    )

    # Winning message
    if won:
        screen.fill(BLACK)

        text = font.render("You Win!", True, GREEN)
        screen.blit(text, (220, 150))

        small_font = pygame.font.SysFont("Arial", 25)
        restart = small_font.render(
            "Press R to Restart", True, WHITE
        )

        screen.blit(restart, (200, 220))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()