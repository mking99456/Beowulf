# main.py

import pygame

from application import Application
from Config.config import SCREEN


def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (SCREEN.width, SCREEN.height)
    )
    pygame.display.set_caption("The Adventures of Beowulf")

    clock = pygame.time.Clock()

    application = Application(
        screen=screen,
        clock=clock,
    )

    try:
        application.run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()