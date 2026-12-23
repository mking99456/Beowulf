# Utilities/background.py

from dataclasses import dataclass
import math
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
        sky_color=(23, 21, 37),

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
        sky_color=(121, 157, 222),
        ground_color=None,
        wrap_x=True,
        scroll_factor=0.5,
    ),

    "building2": BackgroundSpec(
        image_path=(
            BACKGROUND_DIR / "building_background2.png"
        ),
        sky_color=(94, 187, 195),
        ground_color=None,
        wrap_x=True,
        scroll_factor=0.5,
    ),
}



class PreparedBackground:
    """Prepare one background on level load; draw it at camera-relative offsets.

    ``scroll_factor=None`` uses the asset default in ``BackgroundSpec``.
    ``offset=(x, y)`` is a screen-pixel adjustment applied *after* parallax.
    Only the artwork moves: platforms, hazards and the physics ground do not.
    """

    def __init__(
        self,
        spec: BackgroundSpec,
        screen_size,
        *,
        scroll_factor: float | None = None,
        offset: tuple[int, int] = (0, 0),
    ):
        self.spec = spec
        self.screen_size = tuple(map(int, screen_size))
        _, screen_height = self.screen_size

        self.scroll_factor = float(
            spec.scroll_factor if scroll_factor is None else scroll_factor
        )
        if not math.isfinite(self.scroll_factor):
            raise ValueError("Background scroll factor must be finite")

        if len(offset) != 2:
            raise ValueError("Background offset must contain (x, y)")
        self.offset = (float(offset[0]), float(offset[1]))
        if not all(math.isfinite(value) for value in self.offset):
            raise ValueError("Background offsets must be finite")

        if spec.wrap_x and spec.image_path is None:
            raise ValueError("Wrapping backgrounds require an image_path")

        if spec.image_path is not None:
            source = pygame.image.load(spec.image_path).convert_alpha()

            if spec.wrap_x:
                # Scale to the viewport height, retaining aspect ratio.
                target_size = (
                    max(
                        1,
                        round(
                            source.get_width() * screen_height / source.get_height()
                        ),
                    ),
                    screen_height,
                )
            else:
                # Preserve existing non-wrapping background sizing.
                target_size = self.screen_size

            self.image = (
                source if source.get_size() == target_size
                else pygame.transform.scale(source, target_size)
            )
        else:
            self.image = pygame.Surface(self.screen_size).convert()
            if spec.sky_color is None:
                raise ValueError("Procedural backgrounds need a sky_color")

            self.image.fill(spec.sky_color)
            if spec.celestial_body == "sun":
                pygame.draw.circle(self.image, (255, 255, 0), (100, 100), 50)
            elif spec.celestial_body == "moon":
                pygame.draw.circle(self.image, (255, 255, 200), (100, 100), 50)

        # Background images are scaled once. Sample their top/bottom edge colors
        # so moving an image vertically does not expose an arbitrary colored bar.
        edge_x = min(8, self.image.get_width() - 1)
        top_y = 1 if self.image.get_height() > 1 else 0
        bottom_y = self.image.get_height() - 1
        self._top_edge_color = tuple(self.image.get_at((edge_x, top_y))[:3])
        self._bottom_edge_color = tuple(self.image.get_at((edge_x, bottom_y))[:3])

    def draw(self, screen: pygame.Surface, camera_x: float = 0.0):
        """Render camera-relative background imagery, then the fixed ground."""
        offset_x, offset_y = self.offset
        draw_x = round(offset_x - camera_x * self.scroll_factor)
        draw_y = round(offset_y)
        viewport_width, viewport_height = screen.get_size()

        # Always clear the viewport (also handles transparent image pixels).
        screen.fill(self.spec.sky_color or self._top_edge_color)

        # If the art has been shifted, extend its first/last row colors into
        # the newly exposed strip. In particular, a negative Y offset on the
        # buildings won't produce a sky-blue gap below the street.
        if draw_y > 0:
            pygame.draw.rect(
                screen,
                self._top_edge_color,
                (0, 0, viewport_width, min(draw_y, viewport_height)),
            )
        elif draw_y + self.image.get_height() < viewport_height:
            bottom_start = max(0, draw_y + self.image.get_height())
            pygame.draw.rect(
                screen,
                self._bottom_edge_color,
                (0, bottom_start, viewport_width, viewport_height - bottom_start),
            )

        if self.spec.wrap_x:
            tile_width = self.image.get_width()
            # Normalized tile origin keeps screen coverage at any camera x,
            # including large world coordinates and negative image offsets.
            first_x = draw_x % tile_width
            if first_x:
                first_x -= tile_width
            for x in range(first_x, viewport_width, tile_width):
                screen.blit(self.image, (x, draw_y))
        else:
            screen.blit(self.image, (draw_x, draw_y))

        # This strip stays aligned to the physics floor, independently of
        # image offsets and parallax. A None color lets the artwork supply it.
        if self.spec.ground_color is not None:
            pygame.draw.rect(
                screen,
                self.spec.ground_color,
                (
                    0,
                    viewport_height - WORLD.ground_height,
                    viewport_width,
                    WORLD.ground_height,
                ),
            )


def build_background(
    background_id: str,
    screen_size,
    *,
    scroll_factor: float | None = None,
    offset: tuple[int, int] = (0, 0),
) -> PreparedBackground:
    """Resolve asset defaults plus optional per-level rendering overrides."""
    try:
        spec = BACKGROUND_REGISTRY[background_id]
    except KeyError as exc:
        raise KeyError(
            f"Unknown background ID: {background_id!r}. "
            f"Available: {list(BACKGROUND_REGISTRY)}"
        ) from exc

    return PreparedBackground(
        spec,
        screen_size,
        scroll_factor=scroll_factor,
        offset=offset,
    )
