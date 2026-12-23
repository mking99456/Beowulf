# Levels/Level1.py

import pygame

from Levels.Level import Level, PlayerSpawn
from Entities.Avatar import InGameObject, Geometry
from Entities import object_factory
from Config.config import SCREEN, WORLD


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
                color="orange",
            ),
            kind="platform",
            restitution = 0.9
        )
    )

    # ---------------------------------------------------------
    # Collectible
    # ---------------------------------------------------------

    collectibles.add(
        InGameObject(
            name="TennisBall",
            position=(800, upper_platform_y - 25),  # Sit on upper platform.
            geometry=Geometry(
                shape_type="circle",
                width=25,
                height=25,
                color="yellow",
            ),
            kind="collectible",
        )
    )

    # ---------------------------------------------------------
    # Safe zone
    # ---------------------------------------------------------

    safe_zones.add(
        object_factory.make_safe_zone(
            name="Goodie Sack",
            position=(1050, ground_y - 100),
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

    return Level(
        level_id="Level1",
        display_name="The Backyard",

        player_spawn=PlayerSpawn(
            position=pygame.Vector2(150, 450),
        ),
        #world_size = ...
        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        enemies=enemies,
        required_deliveries=1,
        next_level_id = 'Level2',
        transition_images=("IMG_8709.JPG",),
        transition_caption='A ball found. A bigger adventure awaits.',
    )