# Levels/Level1.py

import pygame

from Levels.Level import Level, PlayerSpawn, LevelPhysics
from Entities.Avatar import InGameObject, Geometry


def build_level() -> Level:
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
            position=(700, 400),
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
        InGameObject(
            name="TennisBall",
            position=(800, 350),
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
        InGameObject(
            name="DogHouse",
            position=(1050, 500),
            geometry=Geometry(
                shape_type="rectangle",
                width=100,
                height=100,
                color="green",
            ),
            kind="safe_zone",
        )
    )

    # ---------------------------------------------------------
    # Hazard
    # ---------------------------------------------------------

    hazards.add(
        InGameObject(
            name="MudPit",
            position=(575, 600),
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
        level_id = "Level2",
        display_name = "The Backyard 2",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(150, 450),
            velocity=pygame.Vector2(0, 0),
            facing_direction=1,
        ),
        world_size = pygame.Vector2(1000,1200),
        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        enemies=enemies,
        required_deliveries=1,
        next_level_id = "Level3"
    )