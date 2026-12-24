from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pygame


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ITEM_IMAGE_DIR = PROJECT_ROOT / "Image" / "Item"
MISC_IMAGE_DIR = PROJECT_ROOT / "Image" / "Misc"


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


@dataclass(frozen=True)
class DecorationArtSpec:
    image_path: Path
    default_size: tuple[int, int]


COLLECTIBLE_ART = {
    "tennis_ball": CollectibleArtSpec(
        image_path=(ITEM_IMAGE_DIR / "tennis_ball.png"),
        default_size=(34, 34),  # 27px visible ball with animation padding
    ),
    "chicken_wing": CollectibleArtSpec(
        image_path=(ITEM_IMAGE_DIR / "drumstickchickin.png"),
        default_size=(46, 90),
    ),
}


EQUIPMENT_ART = {
    "moon_helmet": EquipmentArtSpec(
        image_path=(ITEM_IMAGE_DIR / "moonlevelhelmet.png"),
        default_size=(100, 64),
        player_attachment="head",
        mount_point=(52, 27),
        flip_with_player=True,
    ),
}


DECORATION_ART = {
    "rock": DecorationArtSpec(
        image_path=(ITEM_IMAGE_DIR / "rock.png"),
        default_size=(240, 90),
    ),
    "sun": DecorationArtSpec(
        image_path=(MISC_IMAGE_DIR / "sun.png"),
        default_size=(210, 210),
    ),
}


@lru_cache(maxsize=None)
def _load_image(path: Path) -> pygame.Surface:
    """Load each source PNG from disk only once."""
    return pygame.image.load(path).convert_alpha()


def load_collectible_image(
    collectible_id: str,
) -> tuple[pygame.Surface, CollectibleArtSpec]:
    try:
        spec = COLLECTIBLE_ART[collectible_id]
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
        spec = EQUIPMENT_ART[equipment_id]
    except KeyError:
        raise KeyError(
            f"Unknown equipment art ID: "
            f"{equipment_id!r}. "
            f"Available IDs: "
            f"{list(EQUIPMENT_ART)}"
        )

    source_image = _load_image(spec.image_path)
    image = pygame.transform.smoothscale(
        source_image,
        spec.default_size,
    )

    return image, spec


def load_decoration_image(
    decoration_id: str,
) -> tuple[pygame.Surface, DecorationArtSpec]:
    try:
        spec = DECORATION_ART[decoration_id]
    except KeyError:
        raise KeyError(
            f"Unknown decoration art ID: {decoration_id!r}. "
            f"Available IDs: {list(DECORATION_ART)}"
        )

    return _load_image(spec.image_path), spec
