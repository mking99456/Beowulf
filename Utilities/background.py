# Utilities/background.py

from dataclasses import dataclass
from pathlib import Path

import pygame

from Config.config import WORLD


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKGROUND_DIR = PROJECT_ROOT / "Image" / "Background"


@dataclass(frozen=True)
class BackgroundSpec:
    """
    Description of a level background.

    If image_path is supplied, that image is used as the sky/background.
    Otherwise sky_color and celestial_body define a simple procedural
    background.

    ground_color=None means do not render the default ground strip.
    """

    image_path: Path | None = None

    sky_color: tuple[int, int, int] | None = None
    celestial_body: str | None = None

    ground_color: tuple[int, int, int] | None = (
        50,
        205,
        50,
    )


BACKGROUND_REGISTRY = {
    "day": BackgroundSpec(
        sky_color=(135, 206, 235),
        celestial_body="sun",
        ground_color=(50, 205, 50),
    ),

    "night": BackgroundSpec(
        sky_color=(0, 100, 200),
        celestial_body="moon",
        ground_color=(50, 205, 50),
    ),

    "moon": BackgroundSpec(
        image_path=(
            BACKGROUND_DIR
            / "moonlevelbackground.png"
        ),

        # Temporary lunar ground color.
        # Change this later if/when you create dedicated moon ground art.
        ground_color=(110, 110, 110),
    ),
}


def build_background(
    background_id: str,
    screen_size,
) -> pygame.Surface:
    """
    Build and return a complete screen-sized background Surface.

    Call this when a level is loaded, not every frame.
    """

    if background_id not in BACKGROUND_REGISTRY:
        raise KeyError(
            f"Unknown background ID: {background_id!r}. "
            f"Available backgrounds: "
            f"{list(BACKGROUND_REGISTRY)}"
        )

    spec = BACKGROUND_REGISTRY[background_id]

    screen_width, screen_height = screen_size

    surface = pygame.Surface(
        (screen_width, screen_height)
    ).convert()

    # -----------------------------------------------------
    # Image background
    # -----------------------------------------------------

    if spec.image_path is not None:
        image = pygame.image.load(
            spec.image_path
        ).convert_alpha()

        # Scale once when the level loads if needed.
        if image.get_size() != (
            screen_width,
            screen_height,
        ):
            image = pygame.transform.smoothscale(
                image,
                (
                    screen_width,
                    screen_height,
                ),
            )

        surface.blit(image, (0, 0))

    # -----------------------------------------------------
    # Procedural background
    # -----------------------------------------------------

    else:
        if spec.sky_color is None:
            raise ValueError(
                f"Background {background_id!r} has "
                f"neither an image nor a sky color."
            )

        surface.fill(spec.sky_color)

        if spec.celestial_body == "sun":
            pygame.draw.circle(
                surface,
                (255, 255, 0),
                (100, 100),
                50,
            )

        elif spec.celestial_body == "moon":
            pygame.draw.circle(
                surface,
                (255, 255, 200),
                (100, 100),
                50,
            )

    # -----------------------------------------------------
    # Default ground strip
    # -----------------------------------------------------

    if spec.ground_color is not None:
        pygame.draw.rect(
            surface,
            spec.ground_color,
            pygame.Rect(
                0,
                screen_height - WORLD.ground_height,
                screen_width,
                WORLD.ground_height,
            ),
        )

    return surface