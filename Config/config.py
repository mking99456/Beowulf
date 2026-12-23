# config.py
import logging
from dataclasses import dataclass, fields, replace

@dataclass(frozen=True)
class ScreenConfig:
    width: int = 1280
    height: int = 720
    fps: int = 60
    fontsize: int = 25
    show_player_coordinates: bool = True  # if True, display player coordinates on screen

@dataclass(frozen=True)
class WorldConfig:
    # Rendering / geometry
    ground_height: int = 100  # pixels

    # Unit conversion used by physics (meters → pixels)
    meters_to_pixels: float = 300.0

    walls_on: bool = True # if True, player collides with screen edges

@dataclass(frozen=True)
class PlayerConfig:
    #Player size
    height: int = 80  # pixels
    width: int = 80   # pixels

    #Movement parameters
    jump_velocity: float = 4.0 # 5.5      # meters / second
    max_speed: float = 50.0          # meters / second
    move_accel_ground: float = 30.0  # meters / second^2
    move_accel_air: float = 4.0 #0.0     # meters / second^2

    #Player drag
    ground_friction: float = 15.0    # 1/second
    air_friction: float = 0.5 # 1.5        # 1/second
 
    allow_midair_jump: bool = False #True    # if True, jump works even when not grounded
    enable_vertical_intent: bool = False  # if True, vertical movement via input is enabled

@dataclass(frozen=True)
class PhysicsConfig:
    gravity: float = 9.81  # meters / second^2
    collision_restitution: float = 0.2  # fraction of velocity retained after collision
    
    # Below this reflected speed, regard the object as resting.
    resting_velocity_threshold = 1e-3  # pixels per second


@dataclass(frozen=True)
class PhysicsProfile:
    """
    Complete runtime physics configuration.

    Every field must have a concrete value before gameplay begins.
    """
    gravity: float

    ground_friction: float
    air_friction: float

    move_accel_ground: float
    move_accel_air: float

    max_speed: float
    jump_velocity: float

    collision_restitution: float
    resting_velocity_threshold: float

    allow_midair_jump: bool
    enable_vertical_intent: bool


@dataclass(frozen=True)
class PhysicsOverrides:
    """
    Optional per-level changes.

    None means: use the global default.
    """
    gravity: float | None = None

    ground_friction: float | None = None
    air_friction: float | None = None

    move_accel_ground: float | None = None
    move_accel_air: float | None = None

    max_speed: float | None = None
    jump_velocity: float | None = None

    collision_restitution: float | None = None
    resting_velocity_threshold: float | None = None

    allow_midair_jump: bool | None = None
    enable_vertical_intent: bool | None = None

    def resolve(
        self,
        defaults: PhysicsProfile,
    ) -> PhysicsProfile:
        """
        Return a complete profile formed from global defaults plus any
        values explicitly supplied by this level.
        """
        overrides = {
            field_info.name: getattr(self, field_info.name)
            for field_info in fields(self)
            if getattr(self, field_info.name) is not None
        }

        return replace(
            defaults,
            **overrides,
        )

SCREEN = ScreenConfig()
WORLD  = WorldConfig()
PLAYER = PlayerConfig()
PHYSICS = PhysicsConfig()

DEFAULT_PHYSICS_PROFILE = PhysicsProfile(
    gravity=PHYSICS.gravity,

    ground_friction=PLAYER.ground_friction,
    air_friction=PLAYER.air_friction,

    move_accel_ground=PLAYER.move_accel_ground,
    move_accel_air=PLAYER.move_accel_air,

    max_speed=PLAYER.max_speed,
    jump_velocity=PLAYER.jump_velocity,

    collision_restitution=PHYSICS.collision_restitution,
    resting_velocity_threshold=PHYSICS.resting_velocity_threshold,

    allow_midair_jump=PLAYER.allow_midair_jump,
    enable_vertical_intent=PLAYER.enable_vertical_intent,
)

# Shared stylized lunar movement profile for every Moon level.
# Keeping this central prevents different jump and friction values from
# making the same gravity feel different across levels.
MOON_PHYSICS_OVERRIDES = PhysicsOverrides(
    # Original The Moon Park settings, shared by all three Moon levels.
    gravity=6.0,
    ground_friction=5.0,
    air_friction=0.2,
    move_accel_ground=20.0,
    move_accel_air=15.0,
    max_speed=10.0,
    jump_velocity=5.0,
    collision_restitution=0.4,
)

@dataclass(frozen=True)
class DebugConfig:
    log_level: int = logging.INFO