from dataclasses import dataclass, field
import pygame
import Config.config

@dataclass(frozen=True)
class PlayerSpawn:
    position: pygame.Vector2
    velocity: pygame.Vector2 = field(
        default_factory=pygame.Vector2
    )
    facing_direction: int = 1

@dataclass(frozen=True)
class LevelPhysics:
    gravity: float = Config.config.PHYSICS.gravity
    ground_friction: float = Config.config.PLAYER.ground_friction
    air_friction: float = Config.config.PLAYER.air_friction

    move_accel_ground: float = Config.config.PLAYER.move_accel_ground
    move_accel_air: float = Config.config.PLAYER.move_accel_air

    max_speed: float = Config.config.PLAYER.max_speed
    jump_velocity: float = Config.config.PLAYER.jump_velocity

    collision_restitution: float = Config.config.PHYSICS.inelastic_collision_factor
    allow_midair_jump: bool = Config.config.PLAYER.allow_midair_jump

@dataclass
class Level:
    level_id: str
    display_name: str

    world_size: pygame.Vector2

    player_spawn: PlayerSpawn

    physics: LevelPhysics = field(
        default_factory=LevelPhysics
    )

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

    background_id: str = "day"
    music_track: str | None = None