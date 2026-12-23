"""Playtest 12: Midnight Pursuit.

One chicken wing, multiple kinds of danger, and a final no-bark escape.
This is deliberately close to Level 9's successful timing challenge, but
with a standing Canada-goose obstacle and more demanding traversal.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD
from Entities import object_factory as objects
from Entities.Enemy import AmericanGooseGuardian, HomingEnemy, PatrolEnemy
from Levels.Level import Level, PlayerSpawn


WORLD_WIDTH = 4550


def build_level() -> Level:
    floor = SCREEN.height - WORLD.ground_height
    platforms = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()

    # First threat: a stationary, dangerous American goose guarding food.
    wing = objects.make_chicken_wing(
        name="Midnight Snack", position=(610, floor - 40)
    )
    collectibles.add(wing)
    creatures.add(AmericanGooseGuardian(
        name="Midnight Snack Guardian",
        position=(660, floor - 42),
        guarded_item=wing, facing_direction=-1,
        flee_speed=350.0,
    ))

    # A scareable pursuit phase. Bark at the correct distance.
    enemies.add(HomingEnemy(
        name="White Goose Interceptor", species="american",
        position=(1510, floor - 125),
        speed=305.0, detection_radius=495.0,
        flee_speed=520.0, flee_duration=1.4,
    ))

    # A *standing* Canada goose: barking is ineffective; jump around it.
    enemies.add(PatrolEnemy(
        name="Standing Canada Lookout", species="canada",
        position=(2080, floor - 42),
        patrol_min_x=2080, patrol_max_x=2081,
        stationary=True, speed=0.0, direction=-1,
    ))

    # Bridge collision timing: the goose walks on top, mud below.
    bridge_y = floor - 150
    platforms.add(objects.make_platform(
        name="Midnight Goose Bridge", position=(2490, bridge_y),
        width=480, height=25, color="slategray", restitution=0.0,
    ))
    hazards.add(objects.make_hazard(
        name="Bridge Marsh", position=(2615, floor - 45),
        width=205, height=45,
    ))
    enemies.add(PatrolEnemy(
        name="Midnight Canada Patroller", species="canada",
        position=(2750, bridge_y - 42),
        patrol_min_x=2540, patrol_max_x=2870,
        speed=190.0, direction=-1,
    ))

    # Final encounter is immune to bark, followed by a hazard and ledge.
    enemies.add(HomingEnemy(
        name="Relentless Canada Chaser", species="canada",
        position=(3650, floor - 110),
        speed=405.0, detection_radius=590.0,
    ))
    hazards.add(objects.make_hazard(
        name="Last Midnight Trap", position=(4010, floor - 42),
        width=155, height=42,
    ))
    platforms.add(objects.make_platform(
        name="Emergency Escape Ledge", position=(3940, floor - 138),
        width=310, height=25, color="gray", restitution=0.0,
    ))
    safe_zones.add(objects.make_safe_zone(
        name="Safe at Last", position=(4350, floor - 100),
        width=125, height=100,
    ))

    return Level(
        level_id="Level12", display_name="Midnight Pursuit",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(120, floor - PLAYER.height),
            facing_direction=1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        platforms=platforms, hazards=hazards,
        creatures=creatures, enemies=enemies,
        collectibles=collectibles, safe_zones=safe_zones,
        required_deliveries=1, next_level_id='Level13',
        # The current 'night' background is procedural and viewport-fixed.
        background_id="night", background_offset=(0, 0),
        transition_images=("IMG_8609.JPG", "IMG_8709.JPG"),
        transition_caption='The streets are darker, but Beowulf keeps going.',
    )
