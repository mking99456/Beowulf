# Levels/Level3.py

import pygame

from Levels.Level import Level, PlayerSpawn
from Entities.Avatar import InGameObject, Geometry
from Config.config import PhysicsOverrides
from Entities.Enemy import PatrolEnemy
from Config.config import SCREEN, WORLD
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
            position=(1050, 520),
            width=100,
            height=100,
        )
    )

    # ---------------------------------------------------------
    # Patrolling enemy
    # ---------------------------------------------------------

    ground_y = SCREEN.height - WORLD.ground_height
    enemy_height = 42

    enemies.add(
        PatrolEnemy(
            name="Patrol Enemy",
            species="canada",
            position=(
                650,
                ground_y - enemy_height,
            ),
            patrol_min_x=600,
            patrol_max_x=880,
            speed=250.0,
        )
    )


    return Level(
        level_id="Level3",
        display_name="The Backyard 3",

        player_spawn=PlayerSpawn(
            position=pygame.Vector2(150, 450),
            velocity=pygame.Vector2(0, 0),
            facing_direction=1,
        ),

        physics_overrides=PhysicsOverrides(
            gravity=9.8,
            ground_friction=10.0,
            air_friction=1.0,
            move_accel_ground=30.0,
            move_accel_air=8.0,
            max_speed=8.0,
            jump_velocity=5.0,
            collision_restitution=0.0,
        ),

        #world_size=pygame.Vector2(1280, 720),

        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        enemies=enemies,

        required_deliveries=1,
        next_level_id='Level7',
        transition_images=("IMG_8609.JPG",),

        background_id="building",
        background_offset=(0, -7),  # Road edge aligns with ground_y=620.
        #music_id="backyard_theme",
        transition_caption='Beowulf discovers the city is goose territory.',
    )