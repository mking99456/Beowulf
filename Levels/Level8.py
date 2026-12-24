import pygame

from Levels.Level import Level, PlayerSpawn
from Config.config import MOON_PHYSICS_OVERRIDES, SCREEN, WORLD
from Entities import object_factory


def build_level() -> Level:
    platforms = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    decorations = pygame.sprite.Group()
    floor = SCREEN.height - WORLD.ground_height

    platforms.add(
        object_factory.make_platform(
            name="Starting Platform",
            position=(100, 550),
            width=400,
            height=30,
            color="gray",
            restitution=0.0,
        )
    )

    # ---------------------------------------------------------
    # Collectibles
    # ---------------------------------------------------------

    collectibles.add(
        object_factory.make_collectible(
            name="TennisBall",
            position=(800, 450),
        )
    )

    collectibles.add(
        object_factory.make_collectible(
            name="TennisBall",
            position=(300, 400),  # On the platform at y=550.
        )
    )

    safe_zones.add(
        object_factory.make_safe_zone(
            name="Goodie Sack",
            position=(1050, 520),
            width=100,
            height=100,
        )
    )

    hazards.add(
        object_factory.make_hazard(
            name="Box",
            position=pygame.Vector2(300, 300),
        )
    )

    decorations.add(
        object_factory.make_rock(
            name="Moon Rock A",
            position=(630, floor - 70 + 2),
            width=190,
            height=70,
        )
    )
    decorations.add(
        object_factory.make_rock(
            name="Moon Rock B",
            position=(905, floor - 62 + 2),
            width=165,
            height=62,
        )
    )

    return Level(
        level_id="Level8",
        display_name="The Moon",
        player_spawn=PlayerSpawn(
            position=pygame.Vector2(100, 150),
            velocity=pygame.Vector2(100, -1000),
            facing_direction=1,
        ),
        physics_overrides=MOON_PHYSICS_OVERRIDES,
        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        enemies=enemies,
        decorations=decorations,
        required_deliveries=2,
        next_level_id='Level9',
        background_id="moon",
        player_equipment=("moon_helmet",),
        transition_caption='The Moon is quieter than the park. For the moment.',
        transition_images=('IMG_8628.JPG', 'IMG_8720.JPG'),
    )
