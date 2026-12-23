"""Playtest 9: The Night Escape.

A single chicken wing must reach the exit.  The player must bark to free
it, use bark again on a purple pursuer, time a patroller over mud, then
ESCAPE a black bark-immune pursuer while navigating a last obstacle.

No new enemy mechanics, checkpoints, or special win-condition code.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD
from Entities import object_factory
from Entities.Enemy import HomingEnemy, PatrolEnemy, AmericanGooseGuardian
from Levels.Level import Level, PlayerSpawn


WORLD_WIDTH = 3600


def build_level() -> Level:
    ground_y = SCREEN.height - WORLD.ground_height

    platforms = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    # First decision: approach a dangerous guardian or bark from safety.
    wing = object_factory.make_chicken_wing(
        name="Midnight Chicken Wing",
        position=(620, ground_y - 40),  # Wing rests on ground.
    )
    collectibles.add(wing)
    creatures.add(
        AmericanGooseGuardian(
            name="Midnight American Goose Guardian",
            position=(648, ground_y - 42),
            guarded_item=wing,
            facing_direction=-1,
            flee_speed=360.0,
        )
    )

    # A PURPLE pursuer: the player can make it harmless by barking.
    enemies.add(
        HomingEnemy(
            name="Scareable Night Chaser",
            species="american",
            position=(1380, ground_y - 118),
            speed=305.0,
            detection_radius=490.0,
            flee_speed=560.0,
            flee_duration=1.5,
            scareable_by_bark=True,
        )
    )

    # Mid-level timing: patrol walks ON TOP of the safe bridge.
    bridge_y = ground_y - 140
    platforms.add(
        object_factory.make_platform(
            name="Night Patrol Bridge",
            position=(1760, bridge_y),
            width=415,
            height=25,
            color="slategray",
            restitution=0.0,
        )
    )
    enemies.add(
        PatrolEnemy(
            name="Night Bridge Patrol",
            species="canada",
            position=(1915, bridge_y - 42),
            patrol_min_x=1800,
            patrol_max_x=2095,  # Full goose remains on bridge.
            speed=195.0,
            direction=-1,
        )
    )
    hazards.add(
        object_factory.make_hazard(
            name="Night Mud",
            position=(1840, ground_y - 40),
            width=195,
            height=40,
        )
    )

    # A BLACK, bark-immune pursuer. The player must outrun/jump past it.
    enemies.add(
        HomingEnemy(
            name="Unstoppable Night Chaser",
            species="canada",
            position=(2710, ground_y - 92),
            speed=395.0,
            detection_radius=620.0,
            flee_speed=550.0,
            flee_duration=1.5,
            scareable_by_bark=False,
        )
    )

    # One final jump while the immune chaser is active; raised bypass.
    hazards.add(
        object_factory.make_hazard(
            name="Final Mud Patch",
            position=(3100, ground_y - 38),
            width=125,
            height=38,
        )
    )
    platforms.add(
        object_factory.make_platform(
            name="Final Escape Ledge",
            position=(3040, ground_y - 135),
            width=240,
            height=25,
            color="gray",
            restitution=0.0,
        )
    )

    safe_zones.add(
        object_factory.make_safe_zone(
            name="Home at Last",
            position=(3390, ground_y - 100),
            width=125,
            height=100,
            color="forestgreen",
        )
    )

    return Level(
        level_id="Level11",
        display_name="The Night Escape",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(125, ground_y - PLAYER.height),
            facing_direction=1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        creatures=creatures,
        enemies=enemies,
        required_deliveries=1,
        next_level_id='Level12',
        transition_images=("IMG_8700.JPG", "IMG_6499.JPG"),
        transition_caption='Night has fallen. The way home is still long.',
        background_id="night",
        background_scroll_factor=0.08,
    )
