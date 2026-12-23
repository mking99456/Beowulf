"""Act I climax preparation: The Great Goose Flock.

A *single* goodie sack is at the far end. Three American geese jointly guard
one chicken wing, forming a bark-radius timing puzzle. They scatter with
staggered takeoffs and different flight angles. A Canada patrol and a
bark-immune Canada chaser must be handled through movement, not barking.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD
from Entities import object_factory as objects
from Entities.Enemy import HomingEnemy, PatrolEnemy
from Levels.Level import Level, PlayerSpawn

WORLD_WIDTH = 4050


def build_level() -> Level:
    floor = SCREEN.height - WORLD.ground_height
    platforms = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()

    # SECTION A — Three dangerous white geese guard the SAME chicken wing.
    # All three must be frightened before the item can be collected.
    # Beowulf can reach all three with one carefully placed 250 px bark.
    wing = objects.make_chicken_wing(
        name="Goose Flock Chicken Wing", position=(800, floor - 40),
    )
    collectibles.add(wing)

    for index, (x, bias, delay, flight_speed) in enumerate((
        (690, 0.25, 0.00, 310.0),
        (765, 0.75, 0.13, 350.0),
        (840, 1.35, 0.27, 390.0),
    ), start=1):
        enemies.add(PatrolEnemy(
            name=f"Flock Guardian {index}", species="american",
            position=(x, floor - 42),
            patrol_min_x=x, patrol_max_x=x + 1,
            stationary=True, speed=0, direction=-1,
            guarded_item=wing,
            flee_speed=flight_speed, flee_duration=1.8,
            flee_upward_bias=bias, takeoff_delay=delay,
        ))

    # SECTION B — The bridge's Canada goose cannot be barked away.
    bridge_y = floor - 155
    platforms.add(objects.make_platform(
        name="Canada Bridge", position=(1290, bridge_y),
        width=480, height=25, color="slategray", restitution=0.0,
    ))
    hazards.add(objects.make_hazard(
        name="Mud Below the Bridge", position=(1410, floor - 42),
        width=210, height=42,
    ))
    enemies.add(PatrolEnemy(
        name="Canada Bridge Patrol", species="canada",
        position=(1510, bridge_y - 42),
        patrol_min_x=1340, patrol_max_x=1670,
        speed=175.0, direction=-1,
    ))

    # SECTION C — A harmless-looking open approach ends in a Canada chase.
    # Barking is a trap here: it locks Beowulf in place but cannot help.
    enemies.add(HomingEnemy(
        name="Market Canada Chaser", species="canada",
        position=(2590, floor - 130),
        speed=350.0, detection_radius=490.0,
    ))

    # SECTION D — Carry the wing over a final mud trap to the single sack.
    hazards.add(objects.make_hazard(
        name="Final Market Mud", position=(3380, floor - 42),
        width=165, height=42,
    ))
    platforms.add(objects.make_platform(
        name="Final Mud Ledge", position=(3330, floor - 145),
        width=275, height=25, color="gray", restitution=0.0,
    ))
    safe_zones.add(objects.make_safe_zone(
        name="Market Goodie Sack", position=(3820, floor - 100),
        width=120, height=100,
    ))

    return Level(
        level_id="Level10", display_name="The Great Goose Flock",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(115, floor - PLAYER.height),
            facing_direction=1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        platforms=platforms, hazards=hazards,
        creatures=creatures, enemies=enemies,
        collectibles=collectibles, safe_zones=safe_zones,
        required_deliveries=1, next_level_id="Level5",
        background_id="building2", background_scroll_factor=0.25,
        background_offset=(80, -7),
        transition_images=("IMG_8685.JPG", "IMG_8958.JPG"),
        transition_caption="The whole flock took flight. One challenge remains...",
    )
