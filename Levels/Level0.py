import pygame

from Levels.Level import Level, PlayerSpawn, LevelPhysics
from Entities.Avatar import InGameObject, Geometry


def build_level() -> Level:
    platforms = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    
    return Level(
        level_id="Level0",
        display_name="Default",

        player_spawn=PlayerSpawn(
            position=pygame.Vector2(100, 400),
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
        next_level_id="Level1"
    )