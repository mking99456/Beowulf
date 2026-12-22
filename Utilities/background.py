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

    # Repeat the background image horizontally.
    wrap_x: bool = False

    # How quickly the background moves relative to the camera.
    # 0.0 = stationary; 1.0 = world speed; 0.5 = half speed.
    scroll_factor: float = 0.0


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
        wrap_x=True,
        scroll_factor=0.2
    ),

    "building": BackgroundSpec(
        image_path=(
            BACKGROUND_DIR / "building_background.png"
        ),
        sky_color=(94, 187, 195),
        ground_color=None,
        wrap_x=True,
        scroll_factor=0.5,
    ),
}



class PreparedBackground:
    """
    Loads and scales background artwork once.

    The draw() method renders the background using the
    current horizontal camera offset.
    """

    def __init__(self, spec: BackgroundSpec, screen_size):
        self.spec = spec
        self.screen_size = tuple(map(int, screen_size))

        screen_width, screen_height = self.screen_size

        if spec.wrap_x and spec.image_path is None:
            raise ValueError(
                "Repeating backgrounds require an image_path."
            )

        if spec.image_path is not None:
            source = pygame.image.load(
                spec.image_path
            ).convert_alpha()

            if spec.wrap_x:
                # Preserve aspect ratio. Each tile is scaled
                # to the screen height, not screen width.
                tile_width = max(
                    1,
                    round(
                        source.get_width()
                        * screen_height
                        / source.get_height()
                    ),
                )

                target_size = (
                    tile_width,
                    screen_height,
                )
            else:
                # Preserve existing stationary background behavior.
                target_size = self.screen_size

            if source.get_size() == target_size:
                self.image = source
            else:
                self.image = pygame.transform.smoothscale(
                    source,
                    target_size,
                )

        else:
            # Procedurally drawn day/night backgrounds.
            self.image = pygame.Surface(
                self.screen_size
            ).convert()

            if spec.sky_color is None:
                raise ValueError(
                    "Procedural background needs sky_color."
                )

            self.image.fill(spec.sky_color)

            if spec.celestial_body == "sun":
                pygame.draw.circle(
                    self.image,
                    (255, 255, 0),
                    (100, 100),
                    50,
                )

            elif spec.celestial_body == "moon":
                pygame.draw.circle(
                    self.image,
                    (255, 255, 200),
                    (100, 100),
                    50,
                )

    def draw(self, screen, camera_x=0.0):
        """
        Draw the prepared background at the current
        horizontal camera position.
        """

        if self.spec.wrap_x:
            tile_width = self.image.get_width()

            # Wrap the scrolling offset around one tile.
            phase = round(
                camera_x * self.spec.scroll_factor
            ) % tile_width

            screen.fill(
                self.spec.sky_color or (0, 0, 0)
            )

            # Draw enough tiles to cover the viewport.
            for x in range(
                -phase,
                screen.get_width(),
                tile_width,
            ):
                screen.blit(
                    self.image,
                    (x, 0),
                )

        else:
            # Ordinary stationary background.
            screen.blit(
                self.image,
                (0, 0),
            )

        # Draw standard ground where requested.
        if self.spec.ground_color is not None:
            pygame.draw.rect(
                screen,
                self.spec.ground_color,
                pygame.Rect(
                    0,
                    self.screen_size[1] - WORLD.ground_height,
                    self.screen_size[0],
                    WORLD.ground_height,
                ),
            )


def build_background(
    background_id: str,
    screen_size,
) -> PreparedBackground:

    if background_id not in BACKGROUND_REGISTRY:
        raise KeyError(
            f"Unknown background ID: {background_id!r}. "
            f"Available: {list(BACKGROUND_REGISTRY)}"
        )

    return PreparedBackground(
        BACKGROUND_REGISTRY[background_id],
        screen_size,
    )
