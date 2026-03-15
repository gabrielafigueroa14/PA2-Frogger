"""Constants for the Frogger game."""

# Screen dimensions
WIDTH = 672
HEIGHT = 768
SIZE = 48
FPS = 60

# Game settings
LIVES = 3
TIME = 60
TICK_RATE = 60
CAR_SPEED = 0.5
TURTLE_SPEED = 1
LOG_SPEED = 1

# Sprite coordinates
FROG_SPRITE = [1, 1, 16, 16]
EXPLODE_SPRITES = [1, 19, 37, 109]
FROG_DROWNING_SPRITES = [55, 73, 91, 109]
TURTLE_SWIM = [1, 19, 37]
UP_FROG_SPRITE = [1, 1, 16, 16]
LEFT_FROG_SPRITE = [37, 1, 16, 16]
DOWN_FROG_SPRITE = [73, 1, 16, 16]
RIGHT_FROG_SPRITE = [109, 1, 16, 16]
LIVES_SPRITE = [37, 214, 8, 8]
FEMALE_FROG_SPRITES = {
    "up": (45, 16, 16, 16),      # Moving up sprite
    "down": (60, 16, 16, 16),    # Moving down sprite
    "left": (76, 16, 16, 16),    # Moving left sprite
    "right": (92, 16, 16, 16)    # Moving right sprite
}

# Colors
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)

# Asset paths
FONT_PATH = "assets/fonts.ttf"
SPRITE_SHEET_PATH = "assets/arcade_frogger.png"
THEME_MUSIC_PATH = "assets/theme.mp3"
GAME_OVER_IMAGE_PATH = "assets/game_over.jpg"

# Initial positions
CAR_X = [140, 270, 450, 620, 0, 170, 350, 520, 80, 190, 370, 540, 100, 100, 200, 200, 140, 140, 350, 560]
LOGS_X = [48, 288, 528, 0, 480, 24, 360, 696]
TURTLE_X = [i * SIZE for i in range(5, 31)]
TURTLE_X_ANIMATED = [i * SIZE for i in range(1, 7)]

