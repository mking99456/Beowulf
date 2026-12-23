"""Playtest 10: Goose Crossing.

One continuous one-item delivery run. An American standing sentry,
Canada-goose bridge patrol, and American patroller precede a bluebird-guarded
ball and a final sack. Tests building_background2 at slow parallax.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD
from Entities import object_factory as objects
from Entities.Bird import Bluebird
from Entities.Enemy import PatrolEnemy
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

    # SECTION A — An American goose stands in the way; bark to clear it.
    # A stationary PatrolEnemy uses the standing art, without guarding an item.
    enemies.add(PatrolEnemy(
        name="Market Goose Sentry", species="american",
        position=(590, floor - 42),
        patrol_min_x=590, patrol_max_x=591,
        speed=0.0, stationary=True, direction=-1,
        flee_speed=330.0,
    ))

    # SECTION B — A Canada goose walks ON a platform above a muddy crossing.
    bridge_y = floor - 150
    platforms.add(objects.make_platform(
        name="Goose Bridge", position=(1030, bridge_y),
        width=460, height=25, color="slategray", restitution=0.0,
    ))
    hazards.add(objects.make_hazard(
        name="Bridge Mud", position=(1195, floor - 40),
        width=185, height=40,
    ))
    enemies.add(PatrolEnemy(
        name="Canada Goose on the Bridge", species="canada",
        position=(1240, bridge_y - 42),
        patrol_min_x=1080, patrol_max_x=1400,
        speed=170.0, direction=-1,
    ))

    # SECTION C — American patroller responds to bark (unlike the bridge goose).
    enemies.add(PatrolEnemy(
        name="Scareable Street Patrol", species="american",
        position=(2250, floor - 42),
        patrol_min_x=2070, patrol_max_x=2420,
        speed=155.0, flee_speed=380.0,
    ))

    # SECTION D — The sole required pickup is guarded by a harmless bluebird.
    shelf_y = floor - 135
    platforms.add(objects.make_platform(
        name="Bluebird Prize Shelf", position=(2720, shelf_y),
        width=420, height=25, color="gray", restitution=0.0,
    ))
    ball = objects.make_collectible(
        name="Market Tennis Ball", position=(2920, shelf_y - 25)
    )
    collectibles.add(ball)
    bird = Bluebird(
        name="Market Bluebird", position=(2940, shelf_y - 35),
        guard_radius=95.0,
    )
    bird.align_visual_bottom(shelf_y)
    creatures.add(bird)

    # Final obstacle after Beowulf collects the ball.
    hazards.add(objects.make_hazard(
        name="Last Mud Puddle", position=(3440, floor - 40),
        width=165, height=40,
    ))
    platforms.add(objects.make_platform(
        name="Last-Puddle Bypass", position=(3385, floor - 140),
        width=290, height=25, color="slategray", restitution=0.0,
    ))
    safe_zones.add(objects.make_safe_zone(
        name="Market Exit Sack", position=(3820, floor - 100),
        width=120, height=100,
    ))

    return Level(
        level_id="Level10", display_name="Goose Crossing",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(120, floor - PLAYER.height),
            facing_direction=1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        platforms=platforms, hazards=hazards,
        creatures=creatures, enemies=enemies,
        collectibles=collectibles, safe_zones=safe_zones,
        required_deliveries=1, next_level_id="Level11",
        background_id="building2", background_scroll_factor=0.25,
        background_offset=(80, -7),
        transition_images=("IMG_8685.JPG", "IMG_8958.JPG"),
        transition_caption="Beowulf made it across Goose Crossing!",
    )
