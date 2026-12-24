"""Act II finale — Moon Walkway.

The final Moon level builds on Lunar Customs: Beowulf must navigate a
Canada-goose bridge while an American goose intercepts from overhead,
scare the bluebird away from the prize, and escape two final craters with
both an American and a bark-immune Canada homing goose in pursuit.

Uses the same shared lunar physics as Levels 8 and 9.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD, MOON_PHYSICS_OVERRIDES
from Entities import object_factory as objects
from Entities.Bird import Bluebird
from Entities.Enemy import PatrolEnemy, HomingEnemy
from Levels.Level import Level, PlayerSpawn


WORLD_WIDTH = 4150


def build_level() -> Level:
    floor = SCREEN.height - WORLD.ground_height
    platforms = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    decorations = pygame.sprite.Group()

    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    # A gentle first step. The Moon physics profile stays unchanged.
    platforms.add(objects.make_platform(
        name="Moon Launch Step", position=(450, floor - 130),
        width=350, height=25, color="gray", restitution=0.0,
    ))

    # SECTION A: A bark-immune patrol on the bridge and a scareable
    # airborne pursuer at a different height. Bark alone cannot clear both.
    bridge_y = floor - 185
    platforms.add(objects.make_platform(
        name="Moon Patrol Bridge", position=(1050, bridge_y),
        width=490, height=25, color="slategray", restitution=0.0,
    ))
    hazards.add(objects.make_hazard(
        name="Moon Bridge Crater", position=(1170, floor - 45),
        width=220, height=45, color="darkslategray",
    ))
    enemies.add(PatrolEnemy(
        name="Moon Canada Bridge Patrol", species="canada",
        position=(1225, bridge_y - 42),
        patrol_min_x=1100, patrol_max_x=1410,
        speed=175.0, wear_helmet=True, direction=-1,
    ))
    enemies.add(HomingEnemy(
        name="High Moon American Interceptor", species="american",
        position=(1580, floor - 300),
        speed=345.0, detection_radius=625.0,
        flee_speed=545.0, flee_duration=1.6, wear_helmet=True,
    ))

    # SECTION B: Bark to release the single collectible. The nearby
    # American pursuer makes the timing less passive than in the old level.
    shelf_y = floor - 155
    platforms.add(objects.make_platform(
        name="Moon Prize Shelf", position=(1920, shelf_y),
        width=460, height=25, color="gray", restitution=0.0,
    ))
    prize = objects.make_collectible(
        name="Moon Tennis Ball", position=(2140, shelf_y - 34),
        color="yellow",
    )
    collectibles.add(prize)
    bluebird = Bluebird(
        name="Moon Prize Bluebird", position=(2150, shelf_y - 35),
        guard_radius=95.0, wear_helmet=True,
    )
    bluebird.align_visual_bottom(shelf_y)
    creatures.add(bluebird)
    enemies.add(HomingEnemy(
        name="Moon Prize American Pursuer", species="american",
        position=(2600, floor - 225),
        speed=375.0, detection_radius=600.0,
        flee_speed=555.0, flee_duration=1.6, wear_helmet=True,
    ))

    # SECTION C: Two craters with different jump-off points. The Canada
    # homing goose follows through the air and does not respond to barking.
    # The American and Canada threats cannot both be solved by one bark.
    hazards.add(objects.make_hazard(
        name="First Moon Escape Crater", position=(2890, floor - 46),
        width=205, height=46, color="darkslategray",
    ))
    platforms.add(objects.make_platform(
        name="First Moon Escape Ledge", position=(2820, floor - 145),
        width=335, height=25, color="slategray", restitution=0.0,
    ))
    enemies.add(HomingEnemy(
        name="Relentless Moon Canada Chaser", species="canada",
        position=(3410, floor - 260),
        speed=450.0, detection_radius=635.0,
        wear_helmet=True,
    ))
    hazards.add(objects.make_hazard(
        name="Last Moon Crater", position=(3590, floor - 42),
        width=170, height=42, color="darkslategray",
    ))
    platforms.add(objects.make_platform(
        name="Last Moon Landing Ledge", position=(3535, floor - 150),
        width=280, height=25, color="gray", restitution=0.0,
    ))
    safe_zones.add(objects.make_safe_zone(
        name="Moon Base", position=(3920, floor - 100),
        width=125, height=100,
    ))

    decorations.add(objects.make_rock(
        name="Walkway Rock Alpha", position=(775, floor - 70 + 2),
        width=180, height=70,
    ))
    decorations.add(objects.make_rock(
        name="Walkway Rock Beta", position=(2525, floor - 78 + 2),
        width=215, height=78,
    ))
    decorations.add(objects.make_rock(
        name="Walkway Rock Gamma", position=(3800, floor - 72 + 2),
        width=190, height=72,
    ))

    return Level(
        level_id="Level10", display_name="Moon Walkway",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(130, floor - PLAYER.height),
            facing_direction=1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        physics_overrides=MOON_PHYSICS_OVERRIDES,
        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        creatures=creatures,
        enemies=enemies,
        decorations=decorations,
        required_deliveries=1,
        next_level_id="Level11",
        background_id="moon",
        background_scroll_factor=0.08,
        background_offset=(45, -12),
        player_equipment=("moon_helmet",),
        transition_images=("IMG_8628.JPG", "IMG_8720.JPG"),
        transition_caption="Beowulf wakes to find the adventure is not over.",
    )
