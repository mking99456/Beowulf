from dataclasses import dataclass, field
import pygame


@dataclass
class Level:
    player_start: pygame.Vector2
    player_initial_velocity: pygame.Vector2

    platforms: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    hazards: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    collectibles: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    safe_zones: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    enemies: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    goals: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )

    required_deliveries: int = 1
    next_level_id: str | None = None

    physics_overrides: dict = field(default_factory=dict)
    music_track: str | None = None