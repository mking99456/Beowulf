# Utilities/background.py

from dataclasses import dataclass
import math
from functools import lru_cache
from pathlib import Path

import pygame

from Config.config import WORLD


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKGROUND_DIR = PROJECT_ROOT / "Image" / "Background"
MISC_DIR = PROJECT_ROOT / "Image" / "Misc"
SUN_IMAGE_PATH = MISC_DIR / "sun.png"


@dataclass(frozen=True)
class BackgroundSpec:
    """Description of a level background."""

    image_path: Path | None = None
    sky_color: tuple[int, int, int] | None = None
    celestial_body: str | None = None
    ground_color: tuple[int, int, int] | None = (50, 205, 50)
    wrap_x: bool = False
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
        image_path=(BACKGROUND_DIR / "moonlevelbackground.png"),
        sky_color=(23, 21, 37),
        ground_color=(110, 110, 110),
        wrap_x=True,
        scroll_factor=0.2,
    ),
    "building": BackgroundSpec(
        image_path=(BACKGROUND_DIR / "building_background.png"),
        sky_color=(121, 157, 222),
        ground_color=None,
        wrap_x=True,
        scroll_factor=0.5,
    ),
    "building2": BackgroundSpec(
        image_path=(BACKGROUND_DIR / "building_background2.png"),
        sky_color=(94, 187, 195),
        ground_color=None,
        wrap_x=True,
        scroll_factor=0.5,
    ),
}


@lru_cache(maxsize=1)
def _load_sun_sprite() -> pygame.Surface:
    source = pygame.image.load(SUN_IMAGE_PATH).convert_alpha()
    bounds = source.get_bounding_rect(min_alpha=1)
    if bounds.width <= 0 or bounds.height <= 0:
        return source
    return source.subsurface(bounds).copy()


class PreparedBackground:
    """Prepare one background on level load; draw it at camera-relative offsets."""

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

        self._sun_time = 0.0
        self._sun_source = None
        self._sun_center = (110, 100)
        self._sun_base_scale = 0.42

        if spec.image_path is not None:
            source = pygame.image.load(spec.image_path).convert_alpha()

            if spec.wrap_x:
                target_size = (
                    max(1, round(source.get_width() * screen_height / source.get_height())),
                    screen_height,
                )
            else:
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
            if spec.celestial_body == "moon":
                pygame.draw.circle(self.image, (255, 255, 200), (100, 100), 50)
            elif spec.celestial_body == "sun":
                self._sun_source = _load_sun_sprite()

        edge_x = min(8, self.image.get_width() - 1)
        top_y = 1 if self.image.get_height() > 1 else 0
        bottom_y = self.image.get_height() - 1
        self._top_edge_color = tuple(self.image.get_at((edge_x, top_y))[:3])
        self._bottom_edge_color = tuple(self.image.get_at((edge_x, bottom_y))[:3])

    def update(self, dt: float):
        self._sun_time += max(0.0, dt)

    def _draw_animated_sun(self, screen: pygame.Surface):
        if self._sun_source is None:
            return

        pulse = 1.0 + 0.04 * math.sin(self._sun_time * 2.25)
        angle = 4.5 * math.sin(self._sun_time * 0.85)
        sun_image = pygame.transform.rotozoom(
            self._sun_source,
            angle,
            self._sun_base_scale * pulse,
        )
        sun_rect = sun_image.get_rect(center=self._sun_center)
        screen.blit(sun_image, sun_rect)

    def draw(self, screen: pygame.Surface, camera_x: float = 0.0):
        offset_x, offset_y = self.offset
        draw_x = round(offset_x - camera_x * self.scroll_factor)
        draw_y = round(offset_y)
        viewport_width, viewport_height = screen.get_size()

        screen.fill(self.spec.sky_color or self._top_edge_color)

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
            first_x = draw_x % tile_width
            if first_x:
                first_x -= tile_width
            for x in range(first_x, viewport_width, tile_width):
                screen.blit(self.image, (x, draw_y))
        else:
            screen.blit(self.image, (draw_x, draw_y))

        self._draw_animated_sun(screen)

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
