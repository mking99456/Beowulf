"""Act III finale — The Goose Gauntlet.

A fast, one-way escape to the boss arena. Collect a chicken wing near the
start, then run through staggered mud/ledge obstacles while four pursuit
waves release eight American/Canada homing geese BEHIND Beowulf.
Americans can be frightened; Canada geese must be outrun or dodged.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD
from Entities import object_factory as objects
from Entities.Gauntlet import GooseGauntlet
from Levels.Level import Level, PlayerSpawn


WORLD_WIDTH = 5650


def build_level() -> Level:
    floor = SCREEN.height - WORLD.ground_height
    platforms = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()

    # Give the player time to pick up the delivery before the chase begins.
    # Keeping the item on ground level avoids forcing a stationary detour.
    collectibles.add(objects.make_chicken_wing(
        name="Gauntlet Chicken Wing", position=(535, floor - 40),
    ))

    # Each puddle has a nearby jump-off ledge. The pursuing airborne geese
    # make those jumps into timing decisions rather than automatic escapes.
    # There is one delivery sack, so every section must be crossed once.
    obstacles = (
        # (name, mud x, mud width, ledge x, ledge width, height)
        ("First Alley",       1570, 180, 1500, 315, 140),
        ("Goose Bridge",      2760, 230, 2700, 370, 155),
        ("Night Rooftops",    3910, 205, 3850, 330, 165),
        ("Last Dash",         5020, 175, 4950, 300, 145),
    )
    for name, mud_x, mud_width, ledge_x, ledge_width, ledge_height in obstacles:
        hazards.add(objects.make_hazard(
            name=f"{name} Mud", position=(mud_x, floor - 44),
            width=mud_width, height=44,
        ))
        platforms.add(objects.make_platform(
            name=f"{name} Jump Ledge",
            position=(ledge_x, floor - ledge_height),
            width=ledge_width, height=25,
            color="slategray", restitution=0.0,
        ))

    safe_zones.add(objects.make_safe_zone(
        name="Gauntlet Finish Sack", position=(5420, floor - 100),
        width=135, height=100,
    ))

    return Level(
        level_id="Level14", display_name="The Goose Gauntlet",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(120, floor - PLAYER.height),
            facing_direction=1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        platforms=platforms, hazards=hazards,
        creatures=creatures, enemies=enemies,
        collectibles=collectibles, safe_zones=safe_zones,
        chase_encounter=GooseGauntlet(floor_y=floor),
        required_deliveries=1, next_level_id="Level15",
        background_id="building", background_scroll_factor=0.30,
        background_offset=(175, -7),
        transition_images=("IMG_9267.JPG", "IMG_6855.JPG"),
        transition_caption="Beowulf outruns the flock... but something enormous is waiting.",
    )
