import pygame

# Board constants
BOARD_SIZE = 600  # Size of the board area in pixels
MARGIN = 100      # Margin around the board
CELL_SIZE = BOARD_SIZE // 15

COLOR_BG = (245, 245, 245)
COLOR_LINE = (0, 0, 0)
COLORS = {
    'red': (228, 41, 41),
    'green': (24, 180, 44),
    'yellow': (253, 216, 53),
    'blue': (44, 120, 255),
    'white': (255, 255, 255),
    'safe': (180, 200, 240),
}

SAFE_TILES = [1, 9, 14, 22, 27, 35, 40, 48]  # Example indices for safe positions

class Board:
    def __init__(self, surface):
        self.surface = surface
        self.origin = (MARGIN, MARGIN)
        self.size = BOARD_SIZE
        self.cell_size = CELL_SIZE

    def draw(self):
        self.draw_board_frame()
        self.draw_bases()
        self.draw_home_paths()
        self.draw_safe_tiles()
        self.draw_finish_area()
        self.draw_grid_lines()

    def draw_board_frame(self):
        pygame.draw.rect(self.surface, COLOR_LINE, (*self.origin, self.size, self.size), 4)

    def draw_bases(self):
        # Red Base (top-left)
        pygame.draw.rect(self.surface, COLORS['red'], (*self.origin, self.size//3, self.size//3))
        # Green Base (top-right)
        pygame.draw.rect(self.surface, COLORS['green'], (self.origin[0]+2*self.size//3, self.origin[1], self.size//3, self.size//3))
        # Yellow Base (bottom-left)
        pygame.draw.rect(self.surface, COLORS['yellow'], (self.origin[0], self.origin[1]+2*self.size//3, self.size//3, self.size//3))
        # Blue Base (bottom-right)
        pygame.draw.rect(self.surface, COLORS['blue'], (self.origin[0]+2*self.size//3, self.origin[1]+2*self.size//3, self.size//3, self.size//3))

    def draw_home_paths(self):
        # Red Home Path (vertical, left)
        for i in range(6):
            cell_rect = (
                self.origin[0] + self.size//3 + i*self.cell_size,
                self.origin[1] + self.size//3,
                self.cell_size,
                self.cell_size * 6
            )
            pygame.draw.rect(self.surface, COLORS['red'], cell_rect)
        # Green Home Path (horizontal, top)
        for i in range(6):
            cell_rect = (
                self.origin[0] + self.size//3,
                self.origin[1] + self.size//3 + i*self.cell_size,
                self.cell_size * 6,
                self.cell_size
            )
            pygame.draw.rect(self.surface, COLORS['green'], cell_rect)
        # Yellow Home Path (horizontal, bottom)
        for i in range(6):
            cell_rect = (
                self.origin[0] + self.size//3,
                self.origin[1] + self.size//3 + 9*self.cell_size + i*self.cell_size,
                self.cell_size * 6,
                self.cell_size
            )
            pygame.draw.rect(self.surface, COLORS['yellow'], cell_rect)
        # Blue Home Path (vertical, right)
        for i in range(6):
            cell_rect = (
                self.origin[0] + self.size//3 + 9*self.cell_size + i*self.cell_size,
                self.origin[1] + self.size//3,
                self.cell_size,
                self.cell_size * 6
            )
            pygame.draw.rect(self.surface, COLORS['blue'], cell_rect)

    def draw_safe_tiles(self):
        # This can be expanded: for now just draws a star on each SAFE_TILES index
        font = pygame.font.SysFont('Arial', int(self.cell_size*0.5), bold=True)
        # For demonstration, just place in some fixed positions
        for idx, (x, y) in enumerate([(3, 1), (1, 6), (8, 1), (13, 3), (13, 8), (11, 13), (6, 13), (1, 11)]):
            px = self.origin[0] + x*self.cell_size
            py = self.origin[1] + y*self.cell_size
            pygame.draw.rect(self.surface, COLORS['safe'], (px, py, self.cell_size, self.cell_size))
            star = font.render("★", True, (50,50,70))
            self.surface.blit(star, (px + self.cell_size//4, py + self.cell_size//10))

    def draw_finish_area(self):
        # Center finish area, divided into 4 colored triangles
        cx, cy = self.origin[0]+self.size//2, self.origin[1]+self.size//2
        radius = self.cell_size * 3
        pygame.draw.polygon(self.surface, COLORS['red'], [ (cx,cy), (cx-radius, cy), (cx, cy-radius) ])
        pygame.draw.polygon(self.surface, COLORS['green'], [ (cx,cy), (cx+radius, cy), (cx, cy-radius) ])
        pygame.draw.polygon(self.surface, COLORS['yellow'], [ (cx,cy), (cx-radius, cy), (cx, cy+radius) ])
        pygame.draw.polygon(self.surface, COLORS['blue'], [ (cx,cy), (cx+radius, cy), (cx, cy+radius) ])
        pygame.draw.circle(self.surface, COLOR_LINE, (cx, cy), int(radius/2), 2)

    def draw_grid_lines(self):
        # Draw the major grid dividing areas
        for i in range(16):
            offset = self.origin[0] + i * self.cell_size
            pygame.draw.line(self.surface, COLOR_LINE, (offset, self.origin[1]), (offset, self.origin[1]+self.size), 1)
            pygame.draw.line(self.surface, COLOR_LINE, (self.origin[0], self.origin[1]+i*self.cell_size), (self.origin[0]+self.size, self.origin[1]+i*self.cell_size), 1)
