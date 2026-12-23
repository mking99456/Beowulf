from pathlib import Path
from functools import lru_cache
import pygame
from Entities.Avatar import InGameObject, Geometry
from Config.item_assets import load_collectible_image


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
    """
    Create either:

      - a legacy geometric collectible, if collectible_id is None
      - an image-backed collectible, if collectible_id is supplied
    """

    if collectible_id is None:
        width = 25 if width is None else width
        height = 25 if height is None else height

        collectible = InGameObject(
            name=name,
            position=position,
            geometry=Geometry(
                shape_type="circle",
                width=width,
                height=height,
                color=color,
            ),
            kind="collectible",
        )

        collectible.item_id = None

        return collectible

    source_image, art_spec = (
        load_collectible_image(
            collectible_id
        )
    )

    default_width, default_height = (
        art_spec.default_size
    )

    width = (
        default_width
        if width is None
        else width
    )

    height = (
        default_height
        if height is None
        else height
    )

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

    # This will be useful later when inventory/save logic needs
    # stable item types rather than display names.
    collectible.item_id = collectible_id

    return collectible

#For specific collectibles, make refactoring easier:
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

SACK_IMAGE_PATH = (
    Path(__file__).resolve().parents[1]
    / "Image"
    / "Misc"
    / "SACK.png"
)

@lru_cache(maxsize=1)
def load_sack_image():
    return pygame.image.load(
        SACK_IMAGE_PATH
    ).convert_alpha()

def make_safe_zone(
    name,
    position,
    *,
    width=100,
    height=100,
    color="green",
):
    """
    Create a delivery zone displayed as a Goodie Sack.

    The artwork preserves its aspect ratio and sits at
    the bottom of the specified bounding rectangle.
    """

    source = load_sack_image()

    # Preserve the original image proportions.
    scale = min(
        width / source.get_width(),
        height / source.get_height(),
    )

    image_size = (
        max(1, round(source.get_width() * scale)),
        max(1, round(source.get_height() * scale)),
    )

    sack = pygame.transform.scale(
        source,
        image_size,
    )

    # Create a transparent image matching the safe zone's
    # original dimensions.
    image = pygame.Surface(
        (width, height),
        pygame.SRCALPHA,
    )

    # Position the sack at the bottom-center.
    image.blit(
        sack,
        sack.get_rect(
            midbottom=(
                width // 2,
                height,
            )
        ),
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