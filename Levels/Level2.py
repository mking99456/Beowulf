# Levels/Level2.py

import pygame

from Levels.Level import Level, PlayerSpawn
from Entities.Avatar import InGameObject, Geometry
from Entities import object_factory
from Config.config import SCREEN, WORLD
from Entities.Bird import Bluebird


def build_level() -> Level:
    ground_y = SCREEN.height - WORLD.ground_height
    upper_platform_y = 400
    platforms = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    # ---------------------------------------------------------
    # Platforms
    # ---------------------------------------------------------

    platforms.add(
        InGameObject(
            name="Platform1",
            position=(250, 500),
            geometry=Geometry(
                shape_type="rectangle",
                width=300,
                height=30,
                color="gray",
            ),
            kind="platform",
            restitution = None
        )
    )

    platforms.add(
        InGameObject(
            name="Platform2",
            position=(700, upper_platform_y),
            geometry=Geometry(
                shape_type="rectangle",
                width=250,
                height=30,
                color="blue",
            ),
            kind="platform",
            restitution = 0.9
        )
    )

    # ---------------------------------------------------------
    # Collectible
    # ---------------------------------------------------------

    collectibles.add(
        object_factory.make_chicken_wing(
            name="Chicken Wing",
            position=(800, upper_platform_y - 40),  # On the platform.
        )
    )

    # ---------------------------------------------------------
    # Safe zone
    # ---------------------------------------------------------

    safe_zones.add(
        object_factory.make_safe_zone(
            name="Goodie Sack",
            position=(1050, ground_y - 100),  # Rest on the ground.
            width=100,
            height=100,
        )
    )

    # ---------------------------------------------------------
    # Hazard
    # ---------------------------------------------------------

    hazards.add(
        InGameObject(
            name="MudPit",
            position=(575, ground_y - 40),
            geometry=Geometry(
                shape_type="rectangle",
                width=100,
                height=40,
                color="brown",
            ),
            kind="hazard",
        )
    )

    # ---------------------------------------------------------
    # Creatures
    # ---------------------------------------------------------
    creatures = pygame.sprite.Group()

    bluebird = Bluebird(
        name="Backyard Bluebird",
        position=(815, upper_platform_y - 35),
    )
    # Match the *animated* bird's feet to the platform, not its 30x25
    # logical body (which is smaller than the 40x44 artwork).
    bluebird.align_visual_bottom(upper_platform_y)
    creatures.add(bluebird)

    return Level(
        level_id = "Level2",
        display_name = "The Backyard 2",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(150, 450),
            velocity=pygame.Vector2(0, 0),
            facing_direction=1,
        ),
        #world_size = pygame.Vector2(1000,1200),
        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        enemies=enemies,
        creatures=creatures,
        required_deliveries=1,
        next_level_id = 'Level3',
        # Happy.JPEG is not present in this snapshot; use an existing photo.
        transition_images=("IMG_8958.JPG",),
        transition_caption='The bluebirds have a story to tell about a barking dog.',
    )