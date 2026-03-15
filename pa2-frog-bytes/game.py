import pygame
from constants import *

pygame.init()

# Setup screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Frogger 1981")
font = pygame.font.Font(FONT_PATH, 24)

# Load assets
sprites = pygame.image.load(SPRITE_SHEET_PATH)

# Define rects for frog, lives, and background objects
frog_bounding_box = pygame.Rect(WIDTH // 2 - SIZE // 2, HEIGHT - 85, SIZE - 5, SIZE - 8)
lives = [pygame.Rect(10 + i * 25, HEIGHT - 35, SIZE, SIZE) for i in range(LIVES)]
flowers_lower = [pygame.Rect(i * SIZE, HEIGHT - 85, SIZE, SIZE) for i in range(14)]
flowers_upper = [pygame.Rect(i * SIZE, HEIGHT - 375, SIZE, SIZE) for i in range(14)]
home_bounding_box = [pygame.Rect(i * 144, 80, SIZE * 2, SIZE + 20) for i in range(5)]
green_left = [pygame.Rect(96 + i * 144, 80, SIZE - 10, SIZE + 20) for i in range(4)]
green_right = [pygame.Rect(120 + i * 144, 80, SIZE, SIZE + 20) for i in range(4)]
frog_reach_home = [pygame.Rect(WIDTH, HEIGHT, SIZE, SIZE) for i in range(5)]

# Game loop variables
clock = pygame.time.Clock()
current_tick = TICK_RATE
time_left = TIME
lives_left = LIVES
frog_sprite = FROG_SPRITE
frogs_at_home = -1
turtle_swim_index = turtle_underwater_index = frog_explode_sprite_index = frog_drowning_sprite_index = 0
score = hi_score = max_hop = hop = 0
game = turtle_above_water = True
frog_in_animation = frog_jumping_animation = frog_explode_animation = frog_drowning_animation = False

pygame.init()
pygame.mixer.init()
pygame.mixer.music.load(THEME_MUSIC_PATH)
pygame.mixer.music.play(-1)

frog_skin = "male"  # Default skin
frog_direction = "up"  # Default direction (added here)


def restart():
    """
    Resets the game state, including score, lives, and frog position.
    """
    global hi_score, score, lives_left, time_left, frogs_at_home, frog_reach_home, max_hop, hop
    max_hop = hop = score = 0
    hi_score = score
    lives_left = LIVES
    time_left = TIME
    frogs_at_home = -1
    reset_frog()
    frog_reach_home = [pygame.Rect(WIDTH, HEIGHT, SIZE, SIZE) for _ in range(5)]

def reset_frog():
    """
    Resets the frog's position and animation states.
    """
    global time_left, frog_in_animation, frog_jumping_animation, frog_drowning_animation, frog_explode_animation, frog_sprite
    frog_bounding_box.x = WIDTH // 2 - SIZE // 2
    frog_bounding_box.y = HEIGHT - 85
    time_left = TIME
    frog_sprite = FROG_SPRITE
    pygame.time.delay(100)
    frog_in_animation = frog_jumping_animation = frog_explode_animation = frog_drowning_animation = False

def switch_frog_skin():
    """Switches the frog's skin between male and female."""
    global frog_skin
    frog_skin = "female" if frog_skin == "male" else "male"

def draw_logs(x, log_length, position_in_y, new_platforms):
    """
    Draws logs and adds each segment to platforms.

    :param x: Index for log position tracking.
    :param log_length: Number of segments in the log.
    :param position_in_y: Vertical position offset.
    :param new_platforms: List of platforms to append to.
    :return: Updated new_platforms list.
    """
    dx = LOG_SPEED + 1 if log_length > 4 else LOG_SPEED
    LOGS_X[x] += dx
    if LOGS_X[x] > WIDTH:
        LOGS_X[x] = -SIZE * (log_length + 1)

    def draw_log_segment(sprite_index, offset):
        """ Helper function to draw a log segment. """
        log = pygame.Surface((16, 16), pygame.SRCALPHA)
        log.blit(sprites, (0, 0), [sprite_index, 134, 16, 16])
        scaled = pygame.transform.scale(log, (SIZE, SIZE))
        rect = pygame.Rect(LOGS_X[x] + 48 * offset, HEIGHT // 2 - position_in_y, SIZE, SIZE)
        screen.blit(scaled, rect)
        new_platforms.append({'rect': rect, 'type': 'log', 'dx': dx})

    # Draw left, middle, and right segments
    draw_log_segment(1, 1)  # Left segment
    for i in range(1, log_length - 1):
        draw_log_segment(19, i + 1)  # Middle segments
    draw_log_segment(37, log_length)  # Right segment

    return new_platforms

def draw_turtle_common(x, position_in_y, new_platforms, sprite_index, animated=False):
    """
    Draws a turtle (animated or non-animated) and adds it to the platforms.

    :param x: Index for turtle position tracking.
    :param position_in_y: Vertical position offset.
    :param new_platforms: List of platforms to append to.
    :param sprite_index: Sprite index to use.
    :param animated: Whether the turtle is animated.
    :return: Updated new_platforms list.
    """
    turtle_x_list = TURTLE_X_ANIMATED if animated else TURTLE_X

    # Update turtle position
    turtle_x_list[x] -= TURTLE_SPEED
    if turtle_x_list[x] < -SIZE:
        turtle_x_list[x] = WIDTH

    # Create and scale sprite
    turtle = pygame.Surface((16, 16), pygame.SRCALPHA)
    turtle.blit(sprites, (0, 0), [sprite_index, 152, 16, 16])
    scaled = pygame.transform.scale(turtle, (SIZE, SIZE))

    # Draw on screen
    rect = pygame.Rect(turtle_x_list[x], HEIGHT // 2 - position_in_y, SIZE - 10, SIZE - 10)
    screen.blit(scaled, rect)

    # Determine drowning state
    drowning_flag = (sprite_index == 73) if animated else False

    # Append to platforms
    new_platforms.append({'rect': rect, 'type': 'turtle', 'dx': -TURTLE_SPEED, 'drowning': drowning_flag})
    return new_platforms


def draw_turtle_animated(x, sprite_index, position_in_y, new_platforms):
    return draw_turtle_common(x, position_in_y, new_platforms, sprite_index, animated=True)

def draw_turtle(x, position_in_y, new_platforms):
    return draw_turtle_common(x, position_in_y, new_platforms, TURTLE_SWIM[turtle_swim_index])

def draw_cars(car_type, x):
    """
    Draws a car and returns its rectangle for collision detection.

    :param car_type: Type of car sprite.
    :param x: Index for car position tracking.
    :return: Rectangle for collision detection.
    """
    position_in_y, is_wagon = 0, 0
    moving_right = car_type in [37, 55]
    moving_left = car_type in [1, 19, 73]

    if moving_right:
        CAR_X[x] += CAR_SPEED
        if CAR_X[x] > WIDTH:
            CAR_X[x] = -SIZE
        position_in_y = SIZE if car_type != 37 else SIZE * 3
        if car_type == 37:
            CAR_X[x] += 1

    elif moving_left:
        CAR_X[x] -= CAR_SPEED
        if CAR_X[x] < -SIZE:
            CAR_X[x] = WIDTH
        position_in_y = SIZE * (2 if car_type == 1 else 4 if car_type == 73 else 0)
        if car_type == 73:
            CAR_X[x] += 0.2
            is_wagon = 16

    car = pygame.Surface((16 + is_wagon, 16), pygame.SRCALPHA)
    car.blit(sprites, (0, 0), [car_type, 116, 16 + is_wagon, 16])
    scaled = pygame.transform.scale(car, (SIZE + is_wagon * 3, SIZE))
    rect = pygame.Rect(CAR_X[x], HEIGHT - 133 - position_in_y, SIZE + is_wagon * 3, SIZE)
    screen.blit(scaled, rect)
    return rect

def draw_home(i):
    """
    Draws the home location for the frog.

    :param i: Index of the home location.
    """
    frog_goal_rect = pygame.Rect(frog_reach_home[i].x, frog_reach_home[i].y, SIZE, SIZE)
    frog_goal = pygame.Surface((16, 16), pygame.SRCALPHA)
    frog_goal.blit(sprites, (0, 0), [45, 196, 16, 16])
    scaled = pygame.transform.scale(frog_goal, (SIZE, SIZE))
    screen.blit(scaled, frog_goal_rect)


# Draw the static background; append goal and green rects to the given list and return it
def draw_static_background(rects):
    """
    Draws the static background elements like flowers, homes, and green areas.

    :param rects: List to append green area rectangles for collision detection.
    :return: Updated list of rectangles.
    """
    # Flowers
    flower = pygame.Surface((16, 16), pygame.SRCALPHA)
    flower.blit(sprites, (0, 0), [135, 196, 16, 16])
    scaled_flower = pygame.transform.scale(flower, (SIZE, SIZE))
    for rect in flowers_lower + flowers_upper:
        screen.blit(scaled_flower, rect)

    # Homes
    home = pygame.Surface((32, 24), pygame.SRCALPHA)
    home.blit(sprites, (0, 0), [1, 188, 32, 24])
    scaled_home = pygame.transform.scale(home, (96, 72))
    for rect in home_bounding_box:
        screen.blit(scaled_home, rect)

    # Green areas (e.g., grass) used for blocking movement
    green = pygame.Surface((8, 24), pygame.SRCALPHA)
    green.blit(sprites, (0, 0), [35, 188, 8, 24])
    scaled_green = pygame.transform.scale(green, (24, 72))
    for rect in green_left + green_right:
        rects.append(rect)
        screen.blit(scaled_green, rect)

    return rects


def draw_frog():
    """
    Draws the frog sprite, handling different animations such as explosion and drowning.
    """
    global frog_explode_sprite_index, frog_explode_animation

    frog = pygame.Surface((16, 16), pygame.SRCALPHA)  # Ensures transparency
    frog.fill((0, 0, 0, 0))  # Clear the surface

    if frog_explode_animation:
        sprite = [EXPLODE_SPRITES[frog_explode_sprite_index], 80, 16, 16]
    elif frog_drowning_animation:
        sprite = [FROG_DROWNING_SPRITES[frog_drowning_sprite_index], 80, 16, 16]
    else:
        if frog_skin == "male":
            sprite = {
                "up": UP_FROG_SPRITE,
                "down": DOWN_FROG_SPRITE,
                "left": LEFT_FROG_SPRITE,
                "right": RIGHT_FROG_SPRITE
            }[frog_direction]
        else:
            sprite = FEMALE_FROG_SPRITES[frog_direction]

    # Extract sprite correctly
    frog.blit(sprites, (0, 0), pygame.Rect(sprite))
    scaled_frog = pygame.transform.scale(frog, (SIZE, SIZE))
    screen.blit(scaled_frog, frog_bounding_box)


# TODO Task 1: Implement the timer display
#   Implement the timer display by calculating the width of the timer bar based
#   on the remaining time (time_left), scaling it by multiplying time_left by 6.
#   Then, draw a green rectangle on the screen using pygame.draw.rect, positioning
#   it near the bottom-right corner at (WIDTH - 100 - timer_width, HEIGHT - 30).
#   Set the rectangle's width to timer_width and its height to 20 pixels.
def draw_timer():
    """Draws the timer bar on the screen based on the remaining time."""
    # YOUR CODE HERE
    timer_width = time_left * 6
    if time_left <= 5:
        color = (255, 0, 0)
    elif time_left <= 10:
        color = (255, 255, 0)
    else:
        color = (0, 255, 0)

    pygame.draw.rect(screen, color, (WIDTH - 100 - timer_width, HEIGHT - 30, timer_width, 20))



# TODO TASK 2: Implement drawing remaining lives
#   Implement drawing the remaining lives by first creating a transparent surface
#   with dimensions (16, 16) using pygame.Surface and blitting the life sprite
#   onto it with the coordinates from LIVES_SPRITE. Next, scale the life sprite to
#   the desired size using pygame.transform.scale. Finally, loop through the
#   remaining lives (lives_left) and blit each scaled life sprite at its respective
#   position from the lives list.def draw_lives():
def draw_lives():
    """Draws the remaining lives as sprites on the screen."""
    # YOUR CODE HERE
    life = pygame. Surface((16,16), pygame.SRCALPHA)
    life.blit(sprites,(0,0), LIVES_SPRITE)
    scaled_life = pygame.transform.scale(life,(SIZE,SIZE))
    for g in range(lives_left):
        screen.blit(scaled_life,lives[g])

# TODO Task 6: Implement game win check
#   Implement the game win check by first checking if the goal is achieved (i.e., frogs_at_home equals 4).
#   If the goal is reached, increase the score by 1000 points. Then, display a "YOU WON" message by
#   rendering the text with the font object and positioning it at the center of the screen
#   (WIDTH // 2 - 100, HEIGHT // 2). Draw the rendered text using screen.blit and update the display
#   with pygame.display.flip(). Afterward, pause the game for 3 seconds using pygame.time.delay(3000),
#   then call the restart() function to reset the game. Finally, return the updated score.
def check_won():
    """Checks if the goal is achieved and updates the score, displays a winning message, and restarts the game."""
    global frogs_at_home, score

    if frogs_at_home >= 4:  # Ensures it triggers when 4 frogs are placed
        score += 1000
        screen.fill(BLACK)
        win_text = font.render("YOU WON!", True, (255, 255, 255))
        screen.blit(win_text, (WIDTH // 2 - 100, HEIGHT // 2))
        pygame.display.flip()
        pygame.time.delay(3000)
        restart()

    return score

def draw_text():
    """Draws the score, high score, and time labels on the screen."""
    # Draw the current score
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (WIDTH // 2 + 100, 10))

    # Draw the high score
    hi_score_text = font.render(f"Hi-score: {hi_score}", True, (255, 255, 255))
    screen.blit(hi_score_text, (10, 10))

    # Draw the "Time" label
    time_text = font.render("Time", True, (255, 255, 255))
    screen.blit(time_text, (WIDTH - 100, HEIGHT - 30))

# TODO Task 3: Implement scoring
#   Implement scoring by first checking if a new high hop count is reached.
#   If the current hop count is greater than max_hop, update max_hop to the current hop value.
#   Then, if the hop count exceeds max_hop, increase the score by 10 points.
def update_score():
    """Updates the score and max hop count if a new high is reached."""
    global score, hop, max_hop
    # YOUR CODE HERE
    if hop > max_hop:
        max_hop = hop
        score += 10


def draw_turtles_and_platforms(new_platforms):
    """Draws turtles on the screen and adds them to the platform list."""
    # Draw turtles for platforms 0-10
    for i in range(0, 11):
        if i % 5 != 0:
            new_platforms = draw_turtle(i, 38, new_platforms)

    # Draw turtles for platforms 11-25 (excluding certain ones)
    for i in range(11, 26):
        if i not in [11, 14, 15, 16, 17, 20, 23]:
            new_platforms = draw_turtle(i, 182, new_platforms)

    # Draw animated turtles
    for i in range(len(TURTLE_X_ANIMATED)):
        if i < 4:
            new_platforms = draw_turtle_animated(i, turtle_underwater_index * 18 + 1, 38, new_platforms)
        else:
            new_platforms = draw_turtle_animated(i, turtle_underwater_index * 18 + 1, 182, new_platforms)

    return new_platforms


def draw_logs_and_platforms(new_platforms):
    """Draws logs on the screen and adds them to the platform list."""
    # Draw logs for platforms 0 to len(LOGS_X) - 5
    for i in range(0, len(LOGS_X) - 5):
        new_platforms = draw_logs(i, 3, 88, new_platforms)

    # Draw logs for platforms 3 to 4
    for i in range(3, 5):
        new_platforms = draw_logs(i, 6, 136, new_platforms)

    # Draw logs for platforms 5 to 7
    for i in range(5, 8):
        new_platforms = draw_logs(i, 4, 232, new_platforms)

    return new_platforms

def update_animated_water():
    """Updates the animated water elements for the turtle's underwater animation."""
    global turtle_above_water, turtle_underwater_index, turtle_swim_index, current_tick
    if turtle_above_water:
        turtle_underwater_index += 1
    else:
        turtle_underwater_index -= 1

    if turtle_underwater_index == 4:
        turtle_above_water = False
    if turtle_underwater_index == 0:
        turtle_above_water = True

    turtle_swim_index += 1
    if turtle_swim_index > len(TURTLE_SWIM) - 1:
        turtle_swim_index = 0

def update_animated_frog_explode():
    """Updates the frog explosion animation and resets it once it finishes."""
    global frog_explode_sprite_index, frog_explode_animation, current_tick
    if frog_explode_animation:
        if frog_explode_sprite_index == len(EXPLODE_SPRITES) - 1:
            frog_explode_sprite_index = 0
            frog_explode_animation = False
            reset_frog()
        else:
            draw_frog()
            frog_explode_sprite_index += 1

def update_animated_frog_drowning():
    global frog_drowning_sprite_index, frog_drowning_animation, current_tick
    if frog_drowning_animation:
        if frog_drowning_sprite_index == len(FROG_DROWNING_SPRITES) - 1:
            frog_drowning_sprite_index = 0
            frog_drowning_animation = False
            reset_frog()
        else:
            draw_frog()
            frog_drowning_sprite_index += 1


def draw_background_and_ui():
    """Draw the background and UI elements.

    Returns:
        list: A list of green area rectangles from the static background.
    """
    screen.fill(BLACK)
    # Draw water background (upper part)
    pygame.draw.rect(screen, (0, 0, 71), pygame.Rect(0, 0, WIDTH, HEIGHT - 375))
    # Draw static background (goals, green areas, flowers) and update UI elements
    green_rects = draw_static_background([])
    draw_timer()
    draw_lives()
    draw_text()
    return green_rects


def update_platforms_with_turtles(platforms):
    """Draw turtles and update the platforms list.

    Args:
        platforms (list): List of current platform dictionaries.

    Returns:
        list: Updated list of platforms including turtles.
    """
    return draw_turtles_and_platforms(platforms)


def draw_all_homes():
    """Draw all five home areas."""
    for i in range(5):
        draw_home(i)


def draw_all_cars():
    """Draw cars and collect their rectangles for collision detection.

    Returns:
        list: A list of pygame.Rect objects for car collisions.
    """
    car_rects = []
    num_groups = len(CAR_X) // 5
    for i in range(num_groups):
        car_rects.append(draw_cars(19, i))
        car_rects.append(draw_cars(55, i + 4))
        car_rects.append(draw_cars(1, i + 8))
        car_rects.append(draw_cars(37, i + 12))
        car_rects.append(draw_cars(73, i + 16))
    return car_rects


def update_platforms_with_logs(platforms):
    """Draw logs and update the platforms list.

    Args:
        platforms (list): List of current platform dictionaries.

    Returns:
        list: Updated list of platforms including logs.
    """
    return draw_logs_and_platforms(platforms)


def update_animations_if_needed(current_tick):
    """Update water and frog animations if the tick count matches.

    Args:
        current_tick (int): The current tick counter.
    """
    if current_tick % 30 == 0:
        update_animated_water()
        update_animated_frog_explode()
        update_animated_frog_drowning()


def update_frog_animation(current_tick):
    """Reset frog animation flags periodically to allow new moves.

    This resets the frog_in_animation and frog_jumping_animation flags when
    the current tick indicates that the jump animation should complete.

    Args:
        current_tick (int): The current tick counter.
    """
    global frog_sprite, frog_in_animation, frog_jumping_animation
    if current_tick % 20 == 0 and frog_in_animation:
        frog_sprite[0] -= 18
        frog_in_animation = False
        frog_jumping_animation = False


def update_timer_and_check_lives():
    """Update the game timer and reset the frog if time has run out."""
    global time_left, current_tick, lives_left
    if current_tick == 0:
        time_left -= 1
        current_tick = TICK_RATE
    if time_left == 0:
        lives_left -= 1
        reset_frog()

def handle_frog_movement(restricted_bounding_box):
    """Handle frog movement based on key presses.

    This function checks for directional input and moves the frog if
    the destination is not obstructed by a green area.

    Args:
        restricted_bounding_box (list): List of pygame.Rect objects representing green areas.
    """
    global frog_in_animation, frog_jumping_animation, frog_drowning_animation
    global frog_explode_animation, frog_bounding_box, frog_sprite, hop, frog_direction

    keys = pygame.key.get_pressed()

    # Add frog reach home areas to collision check
    for f in frog_reach_home:
        restricted_bounding_box.append(f)

    # Process movement only if no other frog animation is in progress.
    if not (frog_in_animation or frog_jumping_animation or frog_drowning_animation or
            frog_explode_animation):

        if keys[pygame.K_LEFT] and frog_bounding_box.x > 0:
            frog_bounding_box.x -= SIZE
            frog_direction = "left"  # Update direction
            frog_sprite = LEFT_FROG_SPRITE if frog_skin == "male" else FEMALE_FROG_SPRITES["left"]
            frog_in_animation = True

        elif keys[pygame.K_RIGHT] and frog_bounding_box.x + SIZE < WIDTH:
            frog_bounding_box.x += SIZE
            frog_direction = "right"  # Update direction
            frog_sprite = RIGHT_FROG_SPRITE if frog_skin == "male" else FEMALE_FROG_SPRITES["right"]
            frog_in_animation = True

        elif keys[pygame.K_UP]:
            frog_bounding_box.y -= SIZE
            hop += 1
            frog_direction = "up"  # Update direction
            frog_sprite = UP_FROG_SPRITE if frog_skin == "male" else FEMALE_FROG_SPRITES["up"]
            frog_in_animation = True

        elif keys[pygame.K_DOWN] and frog_bounding_box.y + SIZE < HEIGHT - 50:
            frog_bounding_box.y += SIZE
            hop -= 1
            frog_direction = "down"  # Update direction
            frog_sprite = DOWN_FROG_SPRITE if frog_skin == "male" else FEMALE_FROG_SPRITES["down"]
            frog_in_animation = True

        if frog_in_animation:
            draw_frog()
            pygame.display.update()
            pygame.time.delay(100)
            frog_in_animation = False




def handle_collisions(car_rects, platforms):
    """Handle all collision detections in the game loop.

    This includes collisions with cars, water platforms, and goal areas.

    Args:
        car_rects (list): List of car rectangles for collision detection.
        platforms (list): List of platform dictionaries.
    """
    global lives_left, frog_explode_animation, frog_drowning_animation
    global frogs_at_home, score

    # 1. Car collisions: lose a life if a car hits the frog.
    for crect in car_rects:
        if frog_bounding_box.colliderect(crect) and not frog_explode_animation:
            lives_left -= 1
            frog_explode_animation = True
            break

    # 2. Water collisions: handle platform movement or drowning.
    if HEIGHT - 375 > frog_bounding_box.y > 144:
        platform_found = None
        for plat in platforms:
            if frog_bounding_box.colliderect(plat['rect']):
                platform_found = plat
                break
        if platform_found:
            if (platform_found['type'] == 'turtle' and
                    platform_found.get('drowning', False)):
                lives_left -= 1
                reset_frog()
            else:
                frog_bounding_box.x += platform_found['dx']
        elif not frog_drowning_animation:
            lives_left -= 1
            frog_drowning_animation = True

    # 3. Goal collisions: if the frog reaches a home area, update score and reset.
    for grect in home_bounding_box:
        if frog_bounding_box.colliderect(grect) and frogs_at_home <= 5:
            frogs_at_home += 1
            frog_reach_home[frogs_at_home].x = grect.x + 25
            frog_reach_home[frogs_at_home].y = grect.y + 20
            reset_frog()
            score += 50


def update_display_and_tick():
    """Update the display and tick the clock to control FPS."""
    global current_tick
    pygame.display.update()
    clock.tick(FPS)
    current_tick -= 1

# TODO Task 5: Implement game over state
#   Implement the game over state by first checking if the game over condition is
#   met—if there are no lives left (lives_left <= 0) and the frog isn't in a drowning
#   or explosion animation (frog_drowning_animation and frog_explode_animation are both False).
#   If the condition is met, load the "game_over.jpg" image from the assets folder, scale it to
#   fit the screen dimensions (WIDTH, HEIGHT), and display it at position (0, 0). Update the
#   screen to show the game over image, wait for 3 seconds (3000 milliseconds), then quit the
#   game and close the window with pygame.quit().
def check_game_over():
    """Check if the game over condition is met and handle game termination."""
    global lives_left

    if lives_left <= 0 and not (frog_drowning_animation or frog_explode_animation):
            # Load and scale the game over image
            game_over_image = pygame.image.load("assets/game_over.jpg")
            game_over_image = pygame.transform.scale(game_over_image, (WIDTH, HEIGHT))

            # Display the image
            screen.blit(game_over_image, (0, 0))
            pygame.display.flip()

            pygame.time.delay(3000)  # Pause for 3 seconds before exiting
            pygame.quit()
            exit()

    # YOUR CODE HERE


def main_game_loop():
    """Run the main game loop."""
    global game
    while game:
        # Draw background, UI, and get green rectangles.
        green_rects = draw_background_and_ui()

        # Build list of safe platforms.
        platforms = []
        platforms = update_platforms_with_turtles(platforms)
        draw_all_homes()
        car_rects = draw_all_cars()
        platforms = update_platforms_with_logs(platforms)

        # Update animations and timer.
        update_animations_if_needed(current_tick)
        update_frog_animation(current_tick)
        update_timer_and_check_lives()

        # Handle input and frog movement.
        handle_frog_movement(green_rects)
        draw_frog()

        # Check collisions with cars, water, and goals.
        handle_collisions(car_rects, platforms)

        check_won()

        update_display_and_tick()

        # Process events (e.g., window close).
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_c:  # Press 'C' to switch skins
                    switch_frog_skin()

        check_game_over()

    pygame.quit()


# Run the main game loop.
if __name__ == '__main__':
    main_game_loop()
