# config.py
from dataclasses import dataclass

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
    inelastic_collision_factor: float = 0.2  # fraction of velocity retained after collision
    
    # Below this reflected speed, regard the object as resting.
    resting_velocity_threshold = 1e-3  # pixels per second


SCREEN = ScreenConfig()
WORLD  = WorldConfig()
PLAYER = PlayerConfig()
PHYSICS = PhysicsConfig()