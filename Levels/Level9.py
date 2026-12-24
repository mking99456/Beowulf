"""Act II: Lunar Customs — the two-goose bark window.

A moon bridge occupied by a Canada goose teaches careful low-gravity jumps.
At the prize shelf, an American sentry guards the ball while an American
homing goose approaches. A well-timed bark can scare both in one action.
Then Beowulf must cross the last crater while carrying the ball.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD, MOON_PHYSICS_OVERRIDES
from Entities import object_factory as objects
from Entities.Enemy import HomingEnemy, PatrolEnemy
from Levels.Level import Level, PlayerSpawn

WORLD_WIDTH = 3950


def build_level() -> Level:
    floor = SCREEN.height - WORLD.ground_height
    platforms = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    decorations = pygame.sprite.Group()


    # SECTION A — An early, safe approach platform for adjusting to the moon.
    platforms.add(objects.make_platform(
        name="Practice Moon Ledge", position=(370, floor - 125),
        width=330, height=25, color="gray", restitution=0.0,
    ))

    # SECTION B — Canada goose on a raised bridge, with a crater beneath.
    bridge_y = floor - 170
    platforms.add(objects.make_platform(
        name="Lunar Canada Bridge", position=(1010, bridge_y),
        width=480, height=25, color="slategray", restitution=0.0,
    ))
    hazards.add(objects.make_hazard(
        name="First Moon Crater", position=(1140, floor - 48),
        width=205, height=48, color="darkslategray",
    ))
    enemies.add(PatrolEnemy(
        name="Helmeted Canada Patrol", species="canada",
        position=(1220, bridge_y - 42),
        patrol_min_x=1065, patrol_max_x=1390,
        speed=160.0, wear_helmet=True, direction=-1,
    ))

    # SECTION C — Bark timing: sentry holds the prize while a white goose
    # moves toward Beowulf. The bark radius is 250 px in the current game.
    shelf_y = floor - 155
    platforms.add(objects.make_platform(
        name="Customs Prize Shelf", position=(2000, shelf_y),
        width=470, height=25, color="gray", restitution=0.0,
    ))
    prize = objects.make_collectible(
        name="Moon Customs Ball", position=(2210, shelf_y - 34),
    )
    collectibles.add(prize)
    enemies.add(PatrolEnemy(
        name="Helmeted Customs Guardian", species="american",
        position=(2285, shelf_y - 42),
        patrol_min_x=2285, patrol_max_x=2286,
        speed=0, stationary=True, direction=-1,
        guarded_item=prize, wear_helmet=True,
        flee_speed=365.0, flee_upward_bias=0.6,
    ))
    enemies.add(HomingEnemy(
        name="Helmeted Customs Interceptor", species="american",
        position=(2540, shelf_y - 115),
        speed=290.0, detection_radius=530.0,
        flee_speed=530.0, flee_duration=1.5,
        wear_helmet=True,
    ))

    # SECTION D — A final crater immediately after the confrontation.
    hazards.add(objects.make_hazard(
        name="Customs Exit Crater", position=(3340, floor - 45),
        width=175, height=45, color="darkslategray",
    ))
    platforms.add(objects.make_platform(
        name="Moon Escape Ledge", position=(3295, floor - 140),
        width=275, height=25, color="slategray", restitution=0.0,
    ))
    safe_zones.add(objects.make_safe_zone(
        name="Moon Customs Sack", position=(3690, floor - 100),
        width=125, height=100,
    ))

    decorations.add(objects.make_rock(
        name="Customs Rock Left", position=(790, floor - 68 + 2),
        width=185, height=68,
    ))
    decorations.add(objects.make_rock(
        name="Customs Rock Mid", position=(1735, floor - 76 + 2),
        width=205, height=76,
    ))
    decorations.add(objects.make_rock(
        name="Customs Rock Exit", position=(3075, floor - 80 + 2),
        width=220, height=80,
    ))

    return Level(
        level_id="Level9", display_name="Lunar Customs: The Double Bark",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(125, floor - PLAYER.height),
            facing_direction=1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        physics_overrides=MOON_PHYSICS_OVERRIDES,
        platforms=platforms, hazards=hazards,
        creatures=creatures, enemies=enemies,
        collectibles=collectibles, safe_zones=safe_zones,
        decorations=decorations,
        required_deliveries=1, next_level_id="Level10",
        background_id="moon", background_scroll_factor=0.06,
        background_offset=(65, -12),
        player_equipment=("moon_helmet",),
        transition_images=("IMG_8628.JPG", "IMG_8720.JPG"),
        transition_caption="A single bark can clear the lunar landing—if timed well.",
    )
