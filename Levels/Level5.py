
# Levels/Level5.py

import pygame

from Config.config import PLAYER, SCREEN, WORLD
from Entities import object_factory
from Entities.Enemy import HomingEnemy, PatrolEnemy, AmericanGooseGuardian
from Levels.Level import Level, PlayerSpawn


WORLD_WIDTH = 3200


def build_level() -> Level:
    ground_y = SCREEN.height - WORLD.ground_height

    platforms = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    creatures = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    # --------------------------------------------------
    # 1. The chicken wing, guarded by a bird
    # --------------------------------------------------

    wing = object_factory.make_chicken_wing(
        name="Prize Chicken Wing",
        position=(600, ground_y - 40),  # Wing rests on ground.
    )
    collectibles.add(wing)

    creatures.add(
        AmericanGooseGuardian(
            name="American Goose Wing Guardian",
            position=(632, ground_y - 42),
            guarded_item=wing,
            facing_direction=-1,
            flee_speed=300.0,
        )
    )

    # --------------------------------------------------
    # 2. Patrolling enemy and elevated bypass
    # --------------------------------------------------

    # Raised patrol walkway
    patrol_platform_y = ground_y - 155
    patrol_enemy_height = 42

    platforms.add(
        object_factory.make_platform(
            name="Patrol Walkway",
            position=(1120, patrol_platform_y),
            width=380,
            height=25,
            color="gray",
            restitution=0.0,
        )
    )

    enemies.add(
        PatrolEnemy(
            name="Park Patrol",
            species="canada",
            position=(
                1240,
                patrol_platform_y - patrol_enemy_height,
            ),
            patrol_min_x=1155,
            patrol_max_x=1425,  # Full 100px goose stays on walkway.
            speed=175.0,
            direction=-1,
        )
    )

    # --------------------------------------------------
    # 3. Mud crossing
    # --------------------------------------------------

    hazards.add(
        object_factory.make_hazard(
            name="Deep Mud",
            position=(1790, ground_y - 45),
            width=155,
            height=45,
        )
    )

    platforms.add(
        object_factory.make_platform(
            name="Mud Bridge",
            position=(1710, ground_y - 145),
            width=315,
            height=25,
            color="slategray",
            restitution=0.0,
        )
    )

    # --------------------------------------------------
    # 4. Homing enemy that must be frightened away
    # --------------------------------------------------

    enemies.add(
        HomingEnemy(
            name="Park Pursuer",
            species="american",
            position=(2360, ground_y - 175),
            speed=320.0,
            detection_radius=560.0,
            flee_speed=600.0,
            flee_duration=1.5,
            scareable_by_bark=True
        )
    )

    # --------------------------------------------------
    # 5. Final delivery
    # --------------------------------------------------

    safe_zones.add(
        object_factory.make_safe_zone(
            name="Park Exit",
            position=(2950, ground_y - 100),
            width=120,
            height=100,
            color="forestgreen",
        )
    )

    return Level(
        level_id="Level5",
        display_name="The Great Chicken Wing Escape",

        player_spawn=PlayerSpawn(
            position=pygame.Vector2(
                110,
                ground_y - PLAYER.height,
            ),
            velocity=pygame.Vector2(0, 0),
            facing_direction=1,
        ),

        world_size=pygame.Vector2(
            WORLD_WIDTH,
            SCREEN.height,
        ),

        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        creatures=creatures,
        enemies=enemies,

        required_deliveries=1,
        next_level_id='Level6',
        #background_id="day",
        background_id="building",
        background_scroll_factor=0.30,
        background_offset=(0, -7),
        

        transition_caption='The American geese scatter, but not every goose is afraid.',
        transition_images=('IMG_8685.JPG', 'IMG_8958.JPG'),
    )
