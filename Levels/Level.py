from dataclasses import dataclass, field
import pygame
from Config.config import PhysicsOverrides, SCREEN

@dataclass(frozen=True)
class PlayerSpawn:
    position: pygame.Vector2
    velocity: pygame.Vector2 = field(
        default_factory=pygame.Vector2
    )
    facing_direction: int = 1

    player_variant: str | None = None
    disabled_actions: frozenset[str] = frozenset()

@dataclass
class Level:
    level_id: str
    display_name: str
    player_spawn: PlayerSpawn

    # Defaults to one screen. Larger levels override this.
    world_size: pygame.Vector2 = field(
        default_factory=lambda: pygame.Vector2(
            SCREEN.width,
            SCREEN.height,
        )
    )

    physics_overrides: PhysicsOverrides = field(
        default_factory=PhysicsOverrides
    )

    platforms: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    hazards: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    creatures: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    enemies: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    collectibles: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    safe_zones: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    decorations: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    # Optional event-driven pursuit encounter (Level 14); no victory override.
    chase_encounter: object | None = None
    # Optional boss encounter; when present, victory uses boss HP instead of deliveries.
    boss_encounter: object | None = None
    goals: pygame.sprite.Group = field(
        default_factory=pygame.sprite.Group
    )
    required_deliveries: int = 1
    next_level_id: str | None = None

    # ID into Utilities.background.BACKGROUND_REGISTRY.
    # If unspecified, levels use the standard day background.
    background_id: str = "day"
    background_scroll_factor: float | None = None
    background_offset: tuple[int, int] = (0, 0)
    music_track: str | None = None

    player_equipment: tuple[str, ...] = ()

    # Images that may be displayed after completing this level.
    # Filenames are relative to Image/Intermissions/
    transition_images: tuple[str, ...] = ()
    transition_caption: str | None = None
