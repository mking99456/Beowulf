"""Headless smoke check of the new Level 15 and boss mechanics.

Run from the game root (Pygame must be installed):
    SDL_VIDEODRIVER=dummy python scripts/check_boss_level.py
"""

import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame
from Levels.level_loader import load_level
from Entities.Boss import BossEncounter, GiantCanadaGoose, MarchingCanadaGoose
from Entities.Enemy import HomingEnemy

pygame.init()
pygame.display.set_mode((1280, 720))

level = load_level("Level15")
assert isinstance(level.boss_encounter, BossEncounter)
assert isinstance(level.boss_encounter.boss, GiantCanadaGoose)
assert level.boss_encounter.boss.health == 10
assert level.required_deliveries == 0
assert level.next_level_id is None
assert level.boss_encounter.boss in level.enemies

class DummyPlayer:
    position = pygame.Vector2(1000, 540)
    avatar_extent = pygame.Vector2(80, 80)

player = DummyPlayer()
encounter = level.boss_encounter
for _ in range(250):
    level.enemies.update(1/60, player)
    encounter.update(1/60, player, level)

assert any(isinstance(enemy, HomingEnemy) for enemy in level.enemies), "No American geese spawned"
assert any(isinstance(enemy, MarchingCanadaGoose) for enemy in level.enemies), "No Canada marchers spawned"
assert len(encounter.lasers) > 0, "No eye lasers spawned"

# Direct HP contract: no one-hit boss kill; exactly ten hits required.
boss = encounter.boss
for i in range(9):
    assert boss.damage()
    assert boss.health == 9-i
    assert not boss.defeated
assert boss.damage()
assert boss.defeated
assert not boss.damage()
assert boss.health == 0

print("Boss level smoke check passed: spawns, lasers, 10-hit health.")
pygame.quit()
