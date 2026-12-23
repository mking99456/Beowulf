"""Playtest 7: Twin Errands.

Two deliveries to a CENTRAL safe zone.  The left collectible has a harmless
bird guardian; the right collectible has a dangerous guardian, a ground
patroller, and an optional elevated bypass above mud.

Only existing Game/Bird/Enemy/ObjectFactory mechanics are used.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD
from Entities import object_factory
from Entities.Bird import Bluebird
from Entities.Enemy import PatrolEnemy, AmericanGooseGuardian
from Levels.Level import Level, PlayerSpawn


WORLD_WIDTH = 2600


def build_level() -> Level:
    ground_y = SCREEN.height - WORLD.ground_height

    platforms = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    # Central doghouse: each item must be brought back separately.
    safe_zones.add(
        object_factory.make_safe_zone(
            name="Central Doghouse",
            position=(1180, ground_y - 100),
            width=130,
            height=100,
            color="forestgreen",
        )
    )

    # Left route: safe blue bird.  Bark releases the ball, but touch is safe.
    collectibles.add(
        object_factory.make_collectible(
            name="Left Tennis Ball",
            position=(540, ground_y - 25),  # Ball rests on ground.
        )
    )
    bluebird = Bluebird(
        name="Friendly Bluebird Guardian",
        position=(552, ground_y - 35),
        guard_radius=85.0,
    )
    bluebird.align_visual_bottom(ground_y)
    creatures.add(bluebird)

    # Right route: a patroller at ground level, followed by a mud crossing.
    enemies.add(
        PatrolEnemy(
            name="Right Path Patrol",
            species="canada",
            position=(1620, ground_y - 42),
            patrol_min_x=1490,
            patrol_max_x=1770,
            speed=175.0,
            direction=-1,
        )
    )
    hazards.add(
        object_factory.make_hazard(
            name="Right Path Mud",
            position=(1840, ground_y - 40),
            width=135,
            height=40,
        )
    )
    # This ledge is a safer alternative to jumping the mud directly.
    platforms.add(
        object_factory.make_platform(
            name="Mud Bypass Ledge",
            position=(1810, ground_y - 145),
            width=230,
            height=25,
            color="slategray",
            restitution=0.0,
        )
    )

    # Dangerous bird near the chicken wing. Bark before making contact.
    wing = object_factory.make_chicken_wing(
        name="Right Chicken Wing",
        position=(2160, ground_y - 40),  # Wing rests on ground.
    )
    collectibles.add(wing)
    creatures.add(
        AmericanGooseGuardian(
            name="American Goose Wing Guardian",
            position=(2190, ground_y - 42),
            guarded_item=wing,
            facing_direction=-1,
            flee_speed=310.0,
        )
    )

    return Level(
        level_id="Level7",
        display_name="Twin Errands",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(1270, ground_y - PLAYER.height),
            facing_direction=-1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        creatures=creatures,
        enemies=enemies,
        required_deliveries=2,
        next_level_id='Level6',
        background_id="building",
        background_scroll_factor=0.60,
        background_offset=(100, -7),
        transition_images=("IMG_8685.JPG", "IMG_8609.JPG"),
        transition_caption='Two errands, and the neighborhood is getting crowded.',
    )
