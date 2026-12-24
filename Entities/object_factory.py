from pathlib import Path
from functools import lru_cache
import math
import pygame
from Entities.Avatar import InGameObject, Geometry, AnimatedObject
from Config.item_assets import load_collectible_image, load_decoration_image


def _make_canvas(size: tuple[int, int]) -> pygame.Surface:
    return pygame.Surface(size, pygame.SRCALPHA)


def _resize_image(image: pygame.Surface, size: tuple[int, int]) -> pygame.Surface:
    if image.get_size() == size:
        return image.copy()
    return pygame.transform.scale(image, size)


def _build_tennis_ball_frames(
    source_image: pygame.Surface,
    size: tuple[int, int],
) -> list[pygame.Surface]:
    # Leave a transparent border for rotation and bobbing. Without this,
    # rotating a full-sized sprite inside an equally sized canvas clips it.
    # With the 34x34 default canvas, the visible ball is about 27x25 px,
    # comparable to the 25px yellow circles in early levels.
    base_width = max(1, round(size[0] * 0.79))
    base_height = max(1, round(
        base_width * source_image.get_height() / source_image.get_width()
    ))
    if base_height > size[1] * 0.76:
        base_height = max(1, round(size[1] * 0.73))
        base_width = max(1, round(
            base_height * source_image.get_width() / source_image.get_height()
        ))
    base = _resize_image(source_image, (base_width, base_height))

    angles = (-16, -8, 0, 8, 16, 5)
    bob = (0, -1, -2, -1, 0, -1)
    frames = []

    for angle, y_offset in zip(angles, bob):
        rotated = pygame.transform.rotate(base, angle)
        frame = _make_canvas(size)
        # Keep the ball's visible bottom on (or just above) the canvas
        # baseline. Levels place that baseline directly on the platform.
        rect = rotated.get_rect(
            midbottom=(size[0] // 2, size[1] + y_offset)
        )
        frame.blit(rotated, rect)
        frames.append(frame)

    return frames


def _build_rock_frames(
    source_image: pygame.Surface,
    size: tuple[int, int],
) -> list[pygame.Surface]:
    """Very subtle rock motion, with the bottom edge fixed to the floor.

    An earlier vertical bob (0, -2, -1...) made these lunar props appear
    to hover. A tiny height variation retains animation while anchoring
    every frame's opaque bottom row to the same world coordinate.
    """
    frames = []
    for inset in (0, 1, 2, 1, 0, 1):
        current_height = max(1, size[1] - inset)
        resized = _resize_image(source_image, (size[0], current_height))
        frame = _make_canvas(size)
        frame.blit(resized, (0, size[1] - current_height))
        frames.append(frame)
    return frames


def make_platform(
    name,
    position,
    *,
    width=300,
    height=30,
    color="gray",
    restitution=None,
):
    return InGameObject(
        name=name,
        position=position,
        geometry=Geometry(
            shape_type="rectangle",
            width=width,
            height=height,
            color=color,
        ),
        kind="platform",
        restitution=restitution,
    )


def make_collectible(
    name,
    position,
    *,
    collectible_id=None,
    width=None,
    height=None,
    color="yellow",
):
    """Create a collectible.

    If no collectible_id is supplied, use the tennis-ball artwork by default.
    This upgrades legacy calls throughout the level files without requiring
    every tennis-ball placement to be rewritten.
    """

    if collectible_id is None:
        collectible_id = "tennis_ball"

    source_image, art_spec = load_collectible_image(collectible_id)
    default_width, default_height = art_spec.default_size
    width = default_width if width is None else width
    height = default_height if height is None else height

    if collectible_id == "tennis_ball":
        collectible = AnimatedObject(
            name=name,
            position=position,
            frames=_build_tennis_ball_frames(
                source_image,
                (width, height),
            ),
            fps=8.0,
            loop=True,
            kind="collectible",
        )
    else:
        collectible = InGameObject(
            name=name,
            position=position,
            geometry=Geometry(
                shape_type="rectangle",
                width=width,
                height=height,
                image=source_image,
            ),
            kind="collectible",
        )

    collectible.item_id = collectible_id
    return collectible


# For specific collectibles, make refactoring easier:
def make_chicken_wing(
    name,
    position,
    *,
    width=20,
    height=40,
):
    return make_collectible(
        name=name,
        position=position,
        collectible_id="chicken_wing",
        width=width,
        height=height,
    )


def make_rock(
    name,
    position,
    *,
    width=240,
    height=90,
):
    source_image, art_spec = load_decoration_image("rock")
    width = art_spec.default_size[0] if width is None else width
    height = art_spec.default_size[1] if height is None else height
    return AnimatedObject(
        name=name,
        position=position,
        frames=_build_rock_frames(source_image, (width, height)),
        fps=3.5,
        loop=True,
        kind="decoration",
    )


SACK_IMAGE_PATH = (
    Path(__file__).resolve().parents[1]
    / "Image"
    / "Misc"
    / "SACK.png"
)


@lru_cache(maxsize=1)
def load_sack_image():
    return pygame.image.load(SACK_IMAGE_PATH).convert_alpha()


def make_safe_zone(
    name,
    position,
    *,
    width=100,
    height=100,
    color="green",
):
    """Create a delivery zone displayed as a Goodie Sack."""
    source = load_sack_image()

    scale = min(
        width / source.get_width(),
        height / source.get_height(),
    )

    image_size = (
        max(1, round(source.get_width() * scale)),
        max(1, round(source.get_height() * scale)),
    )

    sack = pygame.transform.scale(source, image_size)

    image = pygame.Surface((width, height), pygame.SRCALPHA)
    image.blit(
        sack,
        sack.get_rect(midbottom=(width // 2, height)),
    )

    return InGameObject(
        name=name,
        position=position,
        geometry=Geometry(
            shape_type="rectangle",
            width=width,
            height=height,
            image=image,
        ),
        kind="safe_zone",
    )


def make_hazard(
    name,
    position,
    *,
    width=100,
    height=40,
    color="brown",
):
    return InGameObject(
        name=name,
        position=position,
        geometry=Geometry(
            shape_type="rectangle",
            width=width,
            height=height,
            color=color,
        ),
        kind="hazard",
    )
