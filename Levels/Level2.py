# Levels/Level2.py

import pygame

from Levels.Level import Level, PlayerSpawn
from Entities.Avatar import InGameObject, Geometry
from Entities.object_factory import *
from Entities.Bird import Bird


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
        make_chicken_wing(
            name="Chicken Wing",
            position=(800, 300),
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

    # ---------------------------------------------------------
    # Creatures
    # ---------------------------------------------------------
    creatures = pygame.sprite.Group()

    creatures.add(
        Bird(
            name="Backyard Bird",
            position=(815, 315),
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
        #world_size = pygame.Vector2(1000,1200),
        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        enemies=enemies,
        creatures=creatures,
        required_deliveries=1,
        next_level_id = "Level3",
        transition_images=("Happy.JPEG",),
        transition_caption="Level Complete!",
    )