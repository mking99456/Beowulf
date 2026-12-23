"""Lightweight geometry checks for Beowulf levels.

Run from the project root after installing pygame:
    SDL_VIDEODRIVER=dummy python scripts/audit_level_geometry.py

Reports potential placement problems; does not modify levels.
Deliberately does not flag airborne collectibles: some are puzzles.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pygame

from Config.config import SCREEN, WORLD
from Entities.Bird import Bluebird
from Entities.Enemy import PatrolEnemy
from Levels.level_loader import load_level


def check_level(level):
    warnings = []
    ground_y = SCREEN.height - WORLD.ground_height

    for zone in level.safe_zones:
        delta = zone.rect.bottom - ground_y
        if abs(delta) > 1:
            warnings.append(
                f"Delivery sack {zone.name!r} is {abs(delta)}px "
                + ("below" if delta > 0 else "above")
                + " the ground"
            )

    for bird in level.creatures:
        if not isinstance(bird, Bluebird):
            continue
        support_heights = [ground_y]
        for platform in level.platforms:
            if platform.rect.left <= bird.rect.centerx <= platform.rect.right:
                support_heights.append(platform.rect.top)
        nearest = min(support_heights, key=lambda y: abs(y - bird.rect.bottom))
        delta = bird.rect.bottom - nearest
        if abs(delta) > 2:
            warnings.append(
                f"Bluebird {bird.name!r} feet at {bird.rect.bottom}, "
                f"nearest ground/platform surface at {nearest} (delta {delta:+}px)"
            )

    for enemy in level.enemies:
        if not isinstance(enemy, PatrolEnemy) or enemy.stationary:
            continue
        foot_y = enemy.position.y + enemy.avatar_extent.y
        supported_platforms = [
            p for p in level.platforms
            if abs(p.rect.top - foot_y) <= 1
        ]
        for p in supported_platforms:
            # Patrol bounds describe the 42px logical body's left edge,
            # while the visible goose is centered on the logical body.
            left_at_min = (
                enemy.patrol_min_x + enemy.avatar_extent.x / 2
                - enemy.image.get_width() / 2
            )
            right_at_max = (
                enemy.patrol_max_x + enemy.avatar_extent.x / 2
                + enemy.image.get_width() / 2
            )
            if left_at_min < p.rect.left - 2 or right_at_max > p.rect.right + 2:
                warnings.append(
                    f"Patrol {enemy.name!r} visually overhangs {p.name!r}: "
                    f"x range [{left_at_min:.0f}, {right_at_max:.0f}], "
                    f"platform [{p.rect.left}, {p.rect.right}]"
                )

    for group_name in ("collectibles", "safe_zones", "hazards"):
        for obj in getattr(level, group_name):
            if obj.rect.right < 0 or obj.rect.left > level.world_size.x:
                warnings.append(f"{group_name} {obj.name!r} outside world x bounds")

    return warnings


def main():
    pygame.init()
    pygame.display.set_mode((SCREEN.width, SCREEN.height))
    count = 0
    try:
        for number in range(1, 10):
            level_id = f"Level{number}"
            level = load_level(level_id)
            warnings = check_level(level)
            if warnings:
                count += len(warnings)
                print(f"{level_id}: {len(warnings)} placement warning(s)")
                for warning in warnings:
                    print("  -", warning)
            else:
                print(f"{level_id}: OK")
    finally:
        pygame.quit()
    print(f"\nTotal placement warnings: {count}")
    return 0 if count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
