# main.py

import pygame
import logging
from application import Application
from Config.config import SCREEN
from Utilities.logging_config import configure_logging

logger = logging.getLogger(__name__)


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

    logger.info("Pygame version: %s", pygame.version.ver)
    configure_logging(
        log_level=logging.DEBUG,
    )

    try:
        logger.info("Starting Beowulf")
        application.run()
    except Exception:
        logger.exception("Unhandled exception")
    finally:
        logger.info("Closing The Adventures of Beowulf")
        pygame.quit()


if __name__ == "__main__":
    main()