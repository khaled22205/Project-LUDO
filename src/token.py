import pygame

COLORS = {
    'red': (228, 41, 41),
    'green': (24, 180, 44),
    'yellow': (253, 216, 53),
    'blue': (44, 120, 255),
}

# Each base corner will have a starting offset for tokens
BASE_OFFSETS = {
    'red':     [(1,1), (1,3), (3,1), (3,3)],
    'green':   [(11,1), (13,1), (11,3), (13,3)],
    'yellow':  [(1,11), (3,11), (1,13), (3,13)],
    'blue':    [(11,11), (13,11), (11,13), (13,13)]
}

CELL_SIZE = 600 // 15
MARGIN = 100

# Ludo path index: 0..51, followed by color-specific finish cells 52..57
# Define token main path start position for each color (first step out of base)
PATH_STARTS = {
    'red': 0,
    'green': 13,
    'yellow': 26,
    'blue': 39
}

# We'll use a fixed main path of 52 steps clockwise (relative to (x,y) offsets)
MAIN_PATH = [
    (6,0),(6,1),(6,2),(6,3),(6,4),(5,5), # Up
    (4,6),(3,6),(2,6),(1,6),(0,6),       # Left
    (0,7),(0,8),                         # Down socket left
    (1,8),(2,8),(3,8),(4,8),(5,9),       # Down
    (6,10),(6,11),(6,12),(6,13),(6,14),  # Down
    (7,14),(8,14),                       # right socket down
    (8,13),(8,12),(8,11),(8,10),(9,9),   # Left to top
    (10,8),(11,8),(12,8),(13,8),(14,8),  # Right
    (14,7),(14,6),                       # Up socket right
    (13,6),(12,6),(11,6),(10,6),(9,5),   # Up
    (8,4),(8,3),(8,2),(8,1),(8,0),       # Up
    (7,0)                                # left socket up
] # (repeat/rotate as needed)

# Home columns as color-offset from entry
HOME_PATHS = {
    'red':   [(7,1),(7,2),(7,3),(7,4),(7,5),(7,6)],     # vertical down
    'green': [(13,7),(12,7),(11,7),(10,7),(9,7),(8,7)], # horizontal left
    'yellow':[(7,13),(7,12),(7,11),(7,10),(7,9),(7,8)], # vertical up
    'blue':  [(1,7),(2,7),(3,7),(4,7),(5,7),(6,7)],     # horizontal right
}

class Token:
    def __init__(self, color, index):
        self.color = color
        self.index = index
        self.state = 'base'  # 'base', 'board', 'home'
        # path index: main (0-51), home (0-5), None if in base
        self.path_index = None
        bx, by = BASE_OFFSETS[color][index]
        self.base_coords = (
            MARGIN + bx*CELL_SIZE + CELL_SIZE//2,
            MARGIN + by*CELL_SIZE + CELL_SIZE//2
        )
        self.finished = False
        try:
            self.move_sound = pygame.mixer.Sound('assets/movement.wav')
        except Exception:
            self.move_sound = None
        try:
            self.capture_sound = pygame.mixer.Sound('assets/capture.wav')
        except Exception:
            self.capture_sound = None

    def draw(self, surface):
        x, y = self.pos()
        pygame.draw.circle(surface, COLORS[self.color], (x, y), int(CELL_SIZE*0.4))
        pygame.draw.circle(surface, (30, 30, 30), (x, y), int(CELL_SIZE*0.4), 3)

    def pos(self):
        # Where should this token be drawn?
        if self.state == 'base' or self.path_index is None:
            return self.base_coords
        if self.state == 'board':
            ix = (PATH_STARTS[self.color] + self.path_index) % len(MAIN_PATH)
            spot = MAIN_PATH[ix]
            px = MARGIN + spot[0]*CELL_SIZE + CELL_SIZE//2
            py = MARGIN + spot[1]*CELL_SIZE + CELL_SIZE//2
            return (px, py)
        if self.state == 'home':
            home_spots = HOME_PATHS[self.color]
            if self.path_index is not None and 0 <= self.path_index < len(home_spots):
                hx, hy = home_spots[self.path_index]
                px = MARGIN + hx*CELL_SIZE + CELL_SIZE//2
                py = MARGIN + hy*CELL_SIZE + CELL_SIZE//2
                return (px, py)
            return self.base_coords
        return self.base_coords

    def move_out_of_base(self):
        self.state = 'board'
        self.path_index = 0
        if self.move_sound:
            self.move_sound.play()

    def move_along_path(self, steps):
        if self.state == 'board' and self.path_index is not None:
            self.path_index += steps
            if self.move_sound:
                self.move_sound.play()
            if self.path_index >= len(MAIN_PATH):
                # Try to enter home path
                home_steps = self.path_index - len(MAIN_PATH)
                if home_steps < 6:
                    self.state = 'home'
                    self.path_index = home_steps
                else:
                    # Overshot: cannot move, stay
                    self.path_index -= steps

    def play_capture(self):
        if self.capture_sound:
            self.capture_sound.play()

    def can_move(self, dice_value):
        if self.state == 'base':
            return dice_value == 6
        elif self.state == 'board':
            # Check won't overshoot home
            dist = len(MAIN_PATH) - self.path_index
            if dice_value < dist:
                return True
            elif dice_value == dist:
                return True
            elif dice_value > dist:
                over = dice_value - dist
                return over <= 6 and self.state != 'home' and over + 1 < 7
        elif self.state == 'home':
            # Move forward unless at last cell
            return self.path_index + dice_value < 6
        return False
