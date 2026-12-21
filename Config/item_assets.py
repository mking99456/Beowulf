# Config/item_assets.py

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pygame


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ITEM_IMAGE_DIR = PROJECT_ROOT / "Image" / "Item"


@dataclass(frozen=True)
class CollectibleArtSpec:
    image_path: Path
    default_size: tuple[int, int]


@dataclass(frozen=True)
class EquipmentArtSpec:
    image_path: Path
    default_size: tuple[int, int]

    # Which player attachment point should this equipment follow?
    player_attachment: str

    # Pixel in the equipment image that should be placed exactly
    # at the player's attachment point.
    mount_point: tuple[int, int]

    flip_with_player: bool = True


COLLECTIBLE_ART = {
    "chicken_wing": CollectibleArtSpec(
        image_path=(
            ITEM_IMAGE_DIR
            / "drumstickchickin.png"
        ),

        # Original artwork is 46x90.
        # Start smaller relative to the 64x64 dog.
        # Easy to tune here later.
        #default_size=(30, 59),
        default_size=(46,90),
    ),
}


EQUIPMENT_ART = {
    "moon_helmet": EquipmentArtSpec(
        image_path=(
            ITEM_IMAGE_DIR
            / "moonlevelhelmet.png"
        ),

        default_size=(100, 64),

        player_attachment="head",

        # Approximately bottom-center of the actual helmet artwork.
        mount_point=(52, 27),

        flip_with_player=True,
    ),
}


@lru_cache(maxsize=None)
def _load_image(path: Path) -> pygame.Surface:
    """
    Load each source PNG from disk only once.
    """
    return pygame.image.load(
        path
    ).convert_alpha()


def load_collectible_image(
    collectible_id: str,
) -> tuple[pygame.Surface, CollectibleArtSpec]:
    try:
        spec = COLLECTIBLE_ART[
            collectible_id
        ]
    except KeyError:
        raise KeyError(
            f"Unknown collectible art ID: "
            f"{collectible_id!r}. "
            f"Available IDs: "
            f"{list(COLLECTIBLE_ART)}"
        )

    return _load_image(spec.image_path), spec


def load_equipment_image(
    equipment_id: str,
) -> tuple[pygame.Surface, EquipmentArtSpec]:
    try:
        spec = EQUIPMENT_ART[
            equipment_id
        ]
    except KeyError:
        raise KeyError(
            f"Unknown equipment art ID: "
            f"{equipment_id!r}. "
            f"Available IDs: "
            f"{list(EQUIPMENT_ART)}"
        )

    source_image = _load_image(
        spec.image_path
    )

    image = pygame.transform.smoothscale(
        source_image,
        spec.default_size,
    )

    return image, spec