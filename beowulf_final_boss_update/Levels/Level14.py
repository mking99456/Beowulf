"""Playtest 14: Homeward Bound.

An extended final one-item gauntlet. Bark past a standing American goose,
cross a Canada-goose bridge, fend off an American chaser, collect a wing
guarded by a bluebird, and carry it past an immune Canada goose and mud
to the only safe zone at the far end of the world.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD
from Entities import object_factory as objects
from Entities.Bird import Bluebird
from Entities.Enemy import HomingEnemy, PatrolEnemy
from Levels.Level import Level, PlayerSpawn


WORLD_WIDTH = 5200


def build_level() -> Level:
    floor = SCREEN.height - WORLD.ground_height
    platforms = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()

    # STAGE ONE — Bark to clear a dangerous stationary American sentry.
    enemies.add(PatrolEnemy(
        name="Homeward American Sentry", species="american",
        position=(620, floor - 42),
        patrol_min_x=620, patrol_max_x=621,
        speed=0.0, stationary=True, direction=-1,
        flee_speed=360.0,
    ))

    # Goose patroller on the raised route, mud underneath.
    first_bridge_y = floor - 155
    platforms.add(objects.make_platform(
        name="Homeward Goose Bridge", position=(1110, first_bridge_y),
        width=490, height=25, color="slategray", restitution=0.0,
    ))
    hazards.add(objects.make_hazard(
        name="Bridge Puddle", position=(1280, floor - 45),
        width=185, height=45,
    ))
    enemies.add(PatrolEnemy(
        name="Canada Bridge Patrol", species="canada",
        position=(1320, first_bridge_y - 42),
        patrol_min_x=1160, patrol_max_x=1510,
        speed=195.0, direction=1,
    ))

    # American homing goose; an active bark can clear this interception.
    enemies.add(HomingEnemy(
        name="American Flight Interceptor", species="american",
        position=(1980, floor - 125),
        speed=310.0, detection_radius=510.0,
        flee_speed=580.0, flee_duration=1.5,
    ))
    # STAGE TWO — The bluebird protects the only item, a chicken wing.
    shelf_y = floor - 140
    platforms.add(objects.make_platform(
        name="Bluebird Reward Shelf", position=(2780, shelf_y),
        width=450, height=25, color="gray", restitution=0.0,
    ))
    wing = objects.make_chicken_wing(
        name="Homeward Chicken Wing", position=(2990, shelf_y - 59),
    )
    collectibles.add(wing)
    bird = Bluebird(
        name="Homeward Bluebird", position=(3010, shelf_y - 35),
        guard_radius=100.0,
    )
    bird.align_visual_bottom(shelf_y)
    creatures.add(bird)

    # Scareable American patrol provides another option to use bark.
    enemies.add(PatrolEnemy(
        name="Late American Patrol", species="american",
        position=(3600, floor - 42),
        patrol_min_x=3430, patrol_max_x=3730,
        speed=185.0, direction=-1,
        flee_speed=420.0,
    ))

    # Finale: a Canada goose chases toward a mud trap. Bark is ineffective.
    enemies.add(HomingEnemy(
        name="Final Canada Pursuer", species="canada",
        position=(4150, floor - 105),
        speed=415.0, detection_radius=610.0,
    ))
    hazards.add(objects.make_hazard(
        name="Last Escape Marsh", position=(4570, floor - 42),
        width=165, height=42,
    ))
    platforms.add(objects.make_platform(
        name="Last Escape Ramp", position=(4500, floor - 140),
        width=310, height=25, color="slategray", restitution=0.0,
    ))
    safe_zones.add(objects.make_safe_zone(
        name="Final Goodie Sack", position=(4970, floor - 100),
        width=135, height=100,
    ))

    return Level(
        level_id="Level14", display_name="Homeward Bound",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(120, floor - PLAYER.height),
            facing_direction=1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        platforms=platforms, hazards=hazards,
        creatures=creatures, enemies=enemies,
        collectibles=collectibles, safe_zones=safe_zones,
        required_deliveries=1, next_level_id="Level15",
        background_id="building", background_scroll_factor=0.12,
        background_offset=(175, -7),
        transition_images=("IMG_9267.JPG", "IMG_6855.JPG"),
        transition_caption='The goodies are safe... but the biggest goose is still ahead!',
    )
