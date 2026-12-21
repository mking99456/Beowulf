# Utilities/screen_art.py

from functools import lru_cache
from pathlib import Path

import pygame


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INTERMISSION_DIR = PROJECT_ROOT / "Image" / "Intermissions"


@lru_cache(maxsize=None)
def load_intermission_image(filename: str) -> pygame.Surface:
    """
    Load a photograph once and cache the original Surface.
    """
    path = INTERMISSION_DIR / filename

    if not path.exists():
        raise FileNotFoundError(
            f"Intermission image does not exist: {path}"
        )

    return pygame.image.load(path).convert_alpha()


def fit_image_to_screen(
    image: pygame.Surface,
    screen_size,
) -> pygame.Surface:
    """
    Scale an image to fit entirely within the screen while
    preserving aspect ratio.
    """
    screen_width, screen_height = screen_size
    image_width, image_height = image.get_size()

    scale = min(
        screen_width / image_width,
        screen_height / image_height,
    )

    new_size = (
        round(image_width * scale),
        round(image_height * scale),
    )

    return pygame.transform.smoothscale(
        image,
        new_size,
    )


def draw_centered_image(
    screen: pygame.Surface,
    image: pygame.Surface,
) -> pygame.Rect:
    """
    Center image on screen and return its rendered Rect.
    """
    rect = image.get_rect(
        center=screen.get_rect().center
    )

    screen.blit(image, rect)

    return rect