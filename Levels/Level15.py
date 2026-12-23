"""Final boss: Goosezilla, a giant, laser-firing Canada goose.

Bark to redirect incoming American HOMING geese into the giant's torso.
Canada geese march from right to left and cannot be frightened.
The boss takes ten hits; no deliveries are needed to complete this level.

The boss-introduction cutscene can be added later without changing this level.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD
from Entities import object_factory as objects
from Entities.Boss import BossEncounter, GiantCanadaGoose
from Levels.Level import Level, PlayerSpawn

WORLD_WIDTH = 2300


def build_level() -> Level:
    floor = SCREEN.height - WORLD.ground_height

    platforms = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    # A small platform offers different heights for redirecting a fleeing
    # goose and dodging the giant's eye lasers.
    platforms.add(objects.make_platform(
        name="Left Aiming Perch",
        position=(950, floor - 135),
        width=230, height=24,
        color="slategray", restitution=0.0,
    ))
    platforms.add(objects.make_platform(
        name="Right Aiming Perch",
        position=(1310, floor - 175),
        width=190, height=24,
        color="slategray", restitution=0.0,
    ))

    # A moderate hazard means running straight toward the boss is risky.
    hazards.add(objects.make_hazard(
        name="Goosezilla's Mud",
        position=(1190, floor - 35),
        width=125, height=35,
    ))

    boss = GiantCanadaGoose(left=1760, ground_y=floor, health=10)
    enemies.add(boss)  # Touching the giant is handled by normal enemy collision.
    encounter = BossEncounter(boss, floor_y=floor, world_width=WORLD_WIDTH)

    return Level(
        level_id="Level15",
        display_name="Goosezilla: Final Showdown",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(710, floor - PLAYER.height),
            facing_direction=1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        platforms=platforms,
        hazards=hazards,
        enemies=enemies,
        boss_encounter=encounter,
        required_deliveries=0,
        next_level_id=None,
        background_id="building2",
        background_scroll_factor=0.18,
        background_offset=(120, -7),
        # The app's GAME_COMPLETE screen uses the real Party_Hat.JPEG photo.
        transition_images=("Party_Hat.JPEG",),
        transition_caption="Beowulf defeated the giant goose! Adventure complete!",
    )
