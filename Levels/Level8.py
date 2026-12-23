"""Playtest 8: Moon Walkway.

Test low gravity and airborne bark timing. A patrol occupies a raised
walkway over mud; a bird guards an elevated tennis ball; a scareable
pursuer pressures the last stretch.  The helmet is enabled via level config.
"""

import pygame

from Config.config import PLAYER, SCREEN, WORLD, PhysicsOverrides
from Entities import object_factory
from Entities.Bird import Bluebird
from Entities.Enemy import PatrolEnemy, HomingEnemy
from Levels.Level import Level, PlayerSpawn


WORLD_WIDTH = 3050


def build_level() -> Level:
    ground_y = SCREEN.height - WORLD.ground_height

    platforms = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    # Short introductory step up; platform height is 130 px above the floor.
    platforms.add(
        object_factory.make_platform(
            name="Moon Training Step",
            position=(470, ground_y - 130),
            width=350,
            height=25,
            color="gray",
            restitution=0.0,
        )
    )

    # An elevated PATROL, not a safely bypassed patroller underneath.
    patrol_y = ground_y - 185
    platforms.add(
        object_factory.make_platform(
            name="Moon Patrol Bridge",
            position=(1050, patrol_y),
            width=475,
            height=25,
            color="slategray",
            restitution=0.0,
        )
    )
    enemies.add(
        PatrolEnemy(
            name="Moon Bridge Patrol",
            species="canada",
            position=(1210, patrol_y - 42),
            patrol_min_x=1110,
            patrol_max_x=1400,  # Keep goose and moon helmet on bridge.
            speed=155.0,
            wear_helmet = True
        )
    )
    hazards.add(
        object_factory.make_hazard(
            name="Moon Crater",
            position=(1160, ground_y - 45),
            width=215,
            height=45,
            color="darkslategray",
        )
    )

    # The ball is on a second raised ledge, guarded by a safe bird.
    prize_y = ground_y - 155
    platforms.add(
        object_factory.make_platform(
            name="Moon Prize Shelf",
            position=(1770, prize_y),
            width=410,
            height=25,
            color="gray",
            restitution=0.0,
        )
    )
    collectibles.add(
        object_factory.make_collectible(
            name="Moon Tennis Ball",
            position=(1950, prize_y - 25),  # Ball on prize shelf.
            color="yellow",
        )
    )
    bluebird = Bluebird(
        name="Moon Bluebird",
        position=(1962, prize_y - 35),
        guard_radius=90.0,
        wear_helmet=True,
    )
    bluebird.align_visual_bottom(prize_y)
    creatures.add(bluebird)

    # A final bark-sensitive threat, in open terrain after the ledge.
    enemies.add(
        HomingEnemy(
            name="Moon Pursuer",
            species="american",
            position=(2550, ground_y - 115),
            speed=275.0,
            detection_radius=455.0,
            flee_speed=460.0,
            flee_duration=1.5,
            scareable_by_bark=True,
            wear_helmet=True,
        )
    )

    safe_zones.add(
        object_factory.make_safe_zone(
            name="Moon Base",
            position=(2820, ground_y - 100),
            width=125,
            height=100,
            color="darkseagreen",
        )
    )

    return Level(
        level_id="Level8",
        display_name="Moon Walkway",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(130, ground_y - PLAYER.height),
            facing_direction=1,
        ),
        world_size=pygame.Vector2(WORLD_WIDTH, SCREEN.height),
        physics_overrides=PhysicsOverrides(
            gravity=6.0,
            jump_velocity=3.4,
            ground_friction=6.0,
            air_friction=0.4,
            move_accel_ground=22.0,
            move_accel_air=9.0,
            max_speed=8.0,
            collision_restitution=0.0,
        ),
        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        creatures=creatures,
        enemies=enemies,
        required_deliveries=1,
        next_level_id='Level9',
        background_id="moon",
        background_scroll_factor=0.08,
        background_offset=(45, -12),
        player_equipment=("moon_helmet",),
        transition_images=("IMG_8628.JPG", "IMG_8720.JPG"),
        transition_caption='Beowulf wakes to find the adventure is not over.',
    )
