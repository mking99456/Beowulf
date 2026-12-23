# Entities/bird_art.py
"""Shared, cached bird sprite assets (Surfaces and pixel masks).

All frame numbering is zero-based. The original PNG files are kept as-is.
The size normalization for homing and bluebird sheets trims transparent
margins before fitting the artwork into a stable animation canvas.
"""
from functools import lru_cache
from pathlib import Path

import pygame

from Utilities.animation import load_horizontal_spritesheet

SPRITE_DIR = Path(__file__).resolve().parents[1] / "Image" / "Sprite"

GOOSE_WALK_SIZE = (100, 106)
GOOSE_FLY_SIZE = (120, 73)
BLUEBIRD_STAND_SIZE = (40, 44)
BLUEBIRD_FLY_SIZE = (42, 38)


def _art(frames):
    """Return right images, left images, and both sets of collision masks."""
    right = tuple(frames)
    left = tuple(pygame.transform.flip(f, True, False) for f in right)
    right_masks = tuple(pygame.mask.from_surface(f) for f in right)
    left_masks = tuple(pygame.mask.from_surface(f) for f in left)
    return (right, left, right_masks, left_masks)


def _fit_visible_art(source, canvas_size):
    """Crop transparent padding, scale without stretching, center on canvas.

    Centering the artwork on identical-sized canvases prevents rect/mask
    jitter between frames, even when source poses have different dimensions.
    """
    bounds = source.get_bounding_rect(min_alpha=1)
    canvas = pygame.Surface(canvas_size, pygame.SRCALPHA)
    if bounds.width == 0 or bounds.height == 0:
        return canvas

    cropped = source.subsurface(bounds)
    scale = min(
        canvas_size[0] / bounds.width,
        canvas_size[1] / bounds.height,
    )
    size = (
        max(1, round(bounds.width * scale)),
        max(1, round(bounds.height * scale)),
    )
    scaled = pygame.transform.scale(cropped, size)
    canvas.blit(scaled, scaled.get_rect(center=canvas.get_rect().center))
    return canvas


@lru_cache(maxsize=2)
def goose_walk_art(species):
    """Three-frame patrol strip for either American or Canada geese."""
    if species == "american":
        filename, width, height = "Patroling_goose.png", 217, 231
    elif species == "canada":
        filename, width, height = "Patrolling_canadian_goose.png", 216, 235
    else:
        raise ValueError(f"Unknown goose species: {species!r}")

    frames = load_horizontal_spritesheet(
        SPRITE_DIR / filename, width, height, frame_count=3
    )
    return _art(pygame.transform.scale(f, GOOSE_WALK_SIZE) for f in frames)


@lru_cache(maxsize=2)
def goose_stand_art(species):
    """American: first three idle panels; Canada: still first patrol pose."""
    if species == "canada":
        # One frozen standing frame, without moving the legs.
        return _art((goose_walk_art("canada")[0][0],))
    if species != "american":
        raise ValueError(f"Unknown goose species: {species!r}")
    frames = load_horizontal_spritesheet(
        SPRITE_DIR / "American_Geese.png", 217, 232, frame_count=9
    )[:3]
    return _art(pygame.transform.scale(f, GOOSE_WALK_SIZE) for f in frames)


@lru_cache(maxsize=1)
def american_flee_art():
    """Six-frame takeoff/departure loop, panels 4–9 of American_Geese."""
    frames = load_horizontal_spritesheet(
        SPRITE_DIR / "American_Geese.png", 217, 232, frame_count=9
    )[3:]
    # Keep original frame-relative offsets, including moving wings.
    cropped = (
        f.subsurface(pygame.Rect(0, 0, 217, 132)).copy()
        for f in frames
    )
    return _art(pygame.transform.scale(f, GOOSE_FLY_SIZE) for f in cropped)


@lru_cache(maxsize=2)
def goose_home_art(species):
    """Two-frame airborne pursuit animation, selected by goose species."""
    if species == "american":
        filename = "homing_amercian_bird.png"  # Match existing asset spelling.
    elif species == "canada":
        filename = "homing_goose.png"
    else:
        raise ValueError(f"Unknown goose species: {species!r}")
    frames = load_horizontal_spritesheet(
        SPRITE_DIR / filename, 461, 268, frame_count=2
    )
    return _art(_fit_visible_art(f, GOOSE_FLY_SIZE) for f in frames)


@lru_cache(maxsize=1)
def bluebird_stand_art():
    frames = load_horizontal_spritesheet(
        SPRITE_DIR / "bluebird.png", 461, 268, frame_count=5
    )
    return _art((_fit_visible_art(frames[0], BLUEBIRD_STAND_SIZE),))


@lru_cache(maxsize=1)
def bluebird_fly_art():
    frames = load_horizontal_spritesheet(
        SPRITE_DIR / "bluebird.png", 461, 268, frame_count=5
    )[1:]
    return _art(_fit_visible_art(f, BLUEBIRD_FLY_SIZE) for f in frames)
