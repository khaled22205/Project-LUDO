import pygame
import sys
from board import Board
from game import Game

WINDOW_SIZE = 800, 800
FPS = 60


def main():
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption('Ludo Game')
    clock = pygame.time.Clock()
    board = Board(screen)
    game = Game(screen)

    running = True
    while running:
        event_list = pygame.event.get()
        for event in event_list:
            if event.type == pygame.QUIT:
                running = False

        screen.fill((230, 230, 230))
        board.draw()
        game.update(event_list)
        game.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()
