"""Playtest 11: Lunar Customs.

Low-gravity one-item traversal. Standing, patrolling, and homing helmeted
enemies lead to a bluebird-protected ball and the final moon base sack.
Assumes wear_helmet on Bluebird and HomingEnemy.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD, PhysicsOverrides
from Entities import object_factory as objects
from Entities.Bird import Bluebird
from Entities.Enemy import HomingEnemy, PatrolEnemy
from Levels.Level import Level, PlayerSpawn


WORLD_WIDTH = 3900


def build_level() -> Level:
    floor = SCREEN.height - WORLD.ground_height
    platforms = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()

    # SECTION A — A dangerous helmeted American goose stands on a shelf.
    # Bark scares it away; contact before barking causes fainting.
    guardian_y = floor - 145
    platforms.add(objects.make_platform(
        name="Lunar Sentry Landing", position=(490, guardian_y),
        width=480, height=25, color="gray", restitution=0.0,
    ))
    enemies.add(PatrolEnemy(
        name="Helmeted American Sentry", species="american",
        position=(785, guardian_y - 42),
        patrol_min_x=785, patrol_max_x=786,
        speed=0.0, stationary=True, direction=-1,
        wear_helmet=True, flee_speed=340.0,
    ))

    # SECTION B — Moon crater with a Canada goose patrolling on its bridge.
    bridge_y = floor - 185
    platforms.add(objects.make_platform(
        name="Lunar Goose Bridge", position=(1140, bridge_y),
        width=500, height=25, color="slategray", restitution=0.0,
    ))
    hazards.add(objects.make_hazard(
        name="Crater One", position=(1280, floor - 50),
        width=205, height=50, color="darkslategray",
    ))
    enemies.add(PatrolEnemy(
        name="Helmeted Canada Bridge Goose", species="canada",
        position=(1320, bridge_y - 42),
        patrol_min_x=1190, patrol_max_x=1540,
        speed=160.0, wear_helmet=True,
    ))
    # SECTION C — Bluebird guards the only collectible on a shelf.
    prize_y = floor - 165
    platforms.add(objects.make_platform(
        name="Bluebird Observation Shelf", position=(2110, prize_y),
        width=470, height=25, color="gray", restitution=0.0,
    ))
    ball = objects.make_collectible(
        name="Moon Explorer's Ball", position=(2370, prize_y - 25),
    )
    collectibles.add(ball)
    bird = Bluebird(
        name="Helmeted Moon Bluebird", position=(2390, prize_y - 35),
        guard_radius=100.0, wear_helmet=True,
    )
    bird.align_visual_bottom(prize_y)
    creatures.add(bird)

    # SECTION D — Bark-sensitive airborne American goose behind the shelf.
    enemies.add(HomingEnemy(
        name="Helmeted Lunar Pursuer", species="american",
        position=(3070, floor - 130),
        speed=300.0, detection_radius=500.0,
        flee_speed=550.0, flee_duration=1.5,
        wear_helmet=True,
    ))
    hazards.add(objects.make_hazard(
        name="Final Moon Crater", position=(3350, floor - 45),
        width=175, height=45, color="darkslategray",
    ))
    platforms.add(objects.make_platform(
        name="Crater Leap Ledge", position=(3310, floor - 145),
        width=265, height=25, color="slategray", restitution=0.0,
    ))
    safe_zones.add(objects.make_safe_zone(
        name="Moon Base Sack", position=(3650, floor - 100),
        width=125, height=100,
    ))

    return Level(
        level_id="Level11", display_name="Lunar Customs",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(130, floor - PLAYER.height),
            facing_direction=1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        physics_overrides=PhysicsOverrides(
            gravity=6.0, jump_velocity=3.4,
            ground_friction=6.0, air_friction=0.4,
            move_accel_ground=22.0, move_accel_air=9.0,
            max_speed=8.0, collision_restitution=0.0,
        ),
        platforms=platforms, hazards=hazards,
        creatures=creatures, enemies=enemies,
        collectibles=collectibles, safe_zones=safe_zones,
        required_deliveries=1, next_level_id="Level12",
        background_id="moon", background_scroll_factor=0.06,
        background_offset=(65, -12),
        player_equipment=("moon_helmet",),
        transition_images=("IMG_8628.JPG", "IMG_8720.JPG"),
        transition_caption="Moon customs cleared!",
    )
