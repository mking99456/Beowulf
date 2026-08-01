import pygame

from Levels.Level import Level
from Entities.Avatar import InGameObject, Geometry


def build_level() -> Level:
    platforms = pygame.sprite.Group()
    collectibles = pygame.sprite.Group()
    safe_zones = pygame.sprite.Group()
    hazards = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    
    return Level(
        player_start=pygame.Vector2(100, 400),
        player_initial_velocity=pygame.Vector2(0,0),
        platforms=platforms,
        collectibles=collectibles,
        safe_zones=safe_zones,
        hazards=hazards,
        enemies=enemies,
        required_deliveries=1,
    )