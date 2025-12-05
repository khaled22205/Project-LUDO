import pygame
import random

die_size = 60

class Dice:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rolling = False
        self.face = 1
        self.frames_remaining = 0
        self.roll_result = None  # Final dice value
        self.font = pygame.font.SysFont('Arial', int(die_size*0.7), bold=True)
        try:
            self.roll_sound = pygame.mixer.Sound('assets/roll.wav')
        except Exception:
            self.roll_sound = None

    def roll(self):
        if not self.rolling:
            self.rolling = True
            self.frames_remaining = random.randint(13, 23)
            self.roll_result = random.randint(1, 6)
            if self.roll_sound:
                self.roll_sound.play()

    def update(self):
        if self.rolling:
            if self.frames_remaining > 0:
                self.face = random.randint(1, 6)
                self.frames_remaining -= 1
            else:
                self.rolling = False
                self.face = self.roll_result

    def draw(self, surface):
        rect = pygame.Rect(self.x, self.y, die_size, die_size)
        # Draw die background
        pygame.draw.rect(surface, (250,250,248), rect)
        pygame.draw.rect(surface, (40,40,40), rect, 3)
        # Draw value
        label = self.font.render(str(self.face), True, (24,24,24))
        bx = self.x + die_size//2 - label.get_width()//2
        by = self.y + die_size//2 - label.get_height()//2
        surface.blit(label, (bx, by))

    @property
    def is_rolling(self):
        return self.rolling

    @property
    def last_value(self):
        return self.face
