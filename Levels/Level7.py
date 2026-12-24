import pygame

from Levels.Level import Level, PlayerSpawn
from Entities.Avatar import InGameObject, Geometry
from Config.config import PhysicsOverrides
from Entities import object_factory
from Config.config import SCREEN
from Entities.Enemy import HomingEnemy


def build_level() -> Level:
    platforms = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    collectibles.add(
        object_factory.make_collectible(
            name="Med Tennis Ball",
            position=(1300, 400),
        )
    )

    platforms.add(
        object_factory.make_platform(
            name="Far Platform",
            position=(1800, 450),
            width=400,
        )
    )

    collectibles.add(
        object_factory.make_collectible(
            name="Far Tennis Ball",
            position=(2100, 416),  # Rests on platform at y=450.
        )
    )

    safe_zones.add(
        object_factory.make_safe_zone(
            name="Far Dog House",
            position=(2900, 520),
        )
    )

    enemies.add(
        HomingEnemy(
            name="Homing Enemy",
            species="canada",
            position=(1150, 450),
            speed=400.0,
            detection_radius=550.0,
            flee_speed=1000.0,
            flee_duration=1.5,
            scareable_by_bark=False
        )
    )

    
    return Level(
        level_id="Level7",
        display_name="Big world!",

        player_spawn=PlayerSpawn(
            position=pygame.Vector2(100, 150),
            velocity=pygame.Vector2(100, -1000),
            facing_direction=1,
        ),

        world_size=pygame.Vector2(
            3200,
            SCREEN.height,
        ),

        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        enemies=enemies,

        required_deliveries=2,
        next_level_id='Level8',
        transition_caption='Exhausted by the chase, Beowulf falls into a peculiar dream.',
        transition_images=('IMG_8703.JPG', 'IMG_8700.JPG'),
    )