"""Playtest 13: Cross-Town Fetch.

Return twice to one central sack, carrying items over changing hazards.
The right-hand American *patroller* guards an item; a Canada chaser must
be outrun. A fast parallax value contrasts with Level 10's distant scenery.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD
from Entities import object_factory as objects
from Entities.Bird import Bluebird
from Entities.Enemy import HomingEnemy, PatrolEnemy
from Levels.Level import Level, PlayerSpawn


WORLD_WIDTH = 3850


def build_level() -> Level:
    floor = SCREEN.height - WORLD.ground_height
    platforms = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()

    # Central sack and spawn. Both collectibles must be brought back here.
    safe_zones.add(objects.make_safe_zone(
        name="Town Center Goodie Sack", position=(1800, floor - 100),
        width=135, height=100,
    ))

    # LEFT: Bluebird; fast American homing goose can be frightened away.
    left_shelf_y = floor - 120
    platforms.add(objects.make_platform(
        name="Left Park Bench", position=(350, left_shelf_y),
        width=405, height=25, color="gray", restitution=0.0,
    ))
    left_ball = objects.make_collectible(
        name="Left-Side Tennis Ball", position=(525, left_shelf_y - 25),
    )
    collectibles.add(left_ball)
    bluebird = Bluebird(
        name="Park Bench Bluebird", position=(540, left_shelf_y - 35),
        guard_radius=100.0,
    )
    bluebird.align_visual_bottom(left_shelf_y)
    creatures.add(bluebird)

    enemies.add(HomingEnemy(
        name="Left American Pursuer", species="american",
        position=(990, floor - 130),
        speed=290.0, detection_radius=450.0,
        flee_speed=495.0, flee_duration=1.5,
    ))
    hazards.add(objects.make_hazard(
        name="Left Street Mud", position=(1145, floor - 40),
        width=160, height=40,
    ))
    platforms.add(objects.make_platform(
        name="Left Mud Step", position=(1100, floor - 140),
        width=255, height=25, color="slategray", restitution=0.0,
    ))

    # RIGHT: Cross mud; meet a bark-immune Canada chaser on the way.
    hazards.add(objects.make_hazard(
        name="Right Street Mud", position=(2250, floor - 40),
        width=160, height=40,
    ))
    platforms.add(objects.make_platform(
        name="Right Mud Step", position=(2200, floor - 145),
        width=270, height=25, color="gray", restitution=0.0,
    ))
    enemies.add(HomingEnemy(
        name="Canada Street Chaser", species="canada",
        position=(2670, floor - 130),
        speed=365.0, detection_radius=490.0,
    ))

    # A moving American goose GUARDS the wing; bark must reach its patrol.
    right_wing = objects.make_chicken_wing(
        name="Right-Side Chicken Wing", position=(3320, floor - 40),
    )
    collectibles.add(right_wing)
    enemies.add(PatrolEnemy(
        name="American Wing Patroller", species="american",
        position=(3320, floor - 42),
        patrol_min_x=3130, patrol_max_x=3515,
        speed=160.0, direction=-1,
        guarded_item=right_wing,
        flee_speed=430.0,
    ))

    return Level(
        level_id="Level13", display_name="Cross-Town Fetch",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(1670, floor - PLAYER.height),
            facing_direction=-1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        platforms=platforms, hazards=hazards,
        creatures=creatures, enemies=enemies,
        collectibles=collectibles, safe_zones=safe_zones,
        required_deliveries=2, next_level_id='Level14',
        background_id="building2", background_scroll_factor=0.85,
        background_offset=(-150, -12),
        transition_images=("IMG_6057.JPG", "IMG_6311.JPG"),
        transition_caption='The hard way home is worth it for one more chicken wing.',
    )
