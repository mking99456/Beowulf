
import pygame

from Levels.Level import Level, PlayerSpawn
from Entities.Avatar import InGameObject, Geometry
from Config.config import PhysicsOverrides
from Entities import object_factory


def build_level() -> Level:
    platforms = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    platforms.add(
        InGameObject(
            name="Starting Platform",
            position=(100, 550),
            geometry=Geometry(
                shape_type="rectangle",
                width=400,
                height=30,
                color="gray",
            ),
            kind="platform",
        )
    )

    # ---------------------------------------------------------
    # Collectible
    # ---------------------------------------------------------

    collectibles.add(
        InGameObject(
            name="TennisBall",
            position=(800, 450),
            geometry=Geometry(
                shape_type="circle",
                width=25,
                height=25,
                color="blue",
            ),
            kind="collectible",
        )
    )

    collectibles.add(
        InGameObject(
            name="TennisBall",
            position=(300, 450),
            geometry=Geometry(
                shape_type="circle",
                width=25,
                height=25,
                color="blue",
            ),
            kind="collectible",
        )
    )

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

    hazards.add(object_factory.make_hazard(name="Box",position=pygame.Vector2(300,300)))

    return Level(
        level_id="Level4",
        display_name="The Moon Park",

        player_spawn=PlayerSpawn(
            position=pygame.Vector2(100, 150),
            velocity=pygame.Vector2(100, -1000),
            facing_direction=1,
        ),

        physics_overrides=PhysicsOverrides(
            gravity=6.0,
            ground_friction=5.0,
            air_friction=0.2,
            move_accel_ground=20.0,
            move_accel_air=15.0,
            max_speed=10.0,
            jump_velocity=5.0,
            collision_restitution=0.4,
        ),

        #world_size=pygame.Vector2(1280, 720),

        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        enemies=enemies,

        required_deliveries=2,
        next_level_id="Level5",

        background_id="moon",
        player_equipment=("moon_helmet",),
    )