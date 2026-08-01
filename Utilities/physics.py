import pygame
import math
from Config.config import WORLD, PLAYER, PHYSICS

## Define constants
## Assume all units are in pixels, seconds, and kilograms

GRAVITY_M_PER_S2 = PHYSICS.gravity  # Acceleration due to gravity (m/s^2)
GRAVITY_PX_PER_S2 = GRAVITY_M_PER_S2 * WORLD.meters_to_pixels  # Gravity in pixels/s^2

JUMP_VELOCITY_M_PER_S = PLAYER.jump_velocity  # Initial jump velocity (m/s)
JUMP_VELOCITY_PX_PER_S = JUMP_VELOCITY_M_PER_S * WORLD.meters_to_pixels  # Jump velocity in pixels/s


def apply_acceleration(
    velocity: pygame.Vector2,
    direction: pygame.Vector2,
    magnitude_px_per_s2: float,
    dt: float,
    *,
    normalize_direction: bool = True,
) -> pygame.Vector2:
    """
    Generic acceleration application:
        v <- v + a * dt
    where a = (unit direction) * magnitude.

    Parameters:
      velocity: current velocity (px/s)
      direction: direction of acceleration (Vector2); can be non-unit
      magnitude_px_per_s2: acceleration magnitude (px/s^2)
      dt: timestep (s)
      normalize_direction: normalize direction to unit length if True

    Returns:
      new velocity Vector2 (does not mutate input Vector2)
    """
    v = pygame.Vector2(velocity)
    d = pygame.Vector2(direction)

    if dt == 0 or magnitude_px_per_s2 == 0 or d.length_squared() == 0:
        return v

    if normalize_direction:
        d = d.normalize()

    return v + d * float(magnitude_px_per_s2) * float(dt)


def apply_gravity(velocity: pygame.Vector2, dt: float) -> pygame.Vector2:
    """
    Apply gravity to the vertical velocity (down is +y in pygame).
    Returns a new Vector2 (does not mutate input).
    """
    return apply_acceleration(
        velocity=velocity,
        direction=pygame.Vector2(0, 1),
        magnitude_px_per_s2=GRAVITY_PX_PER_S2,
        dt=dt,
        normalize_direction=False,
    )


def jump(velocity: pygame.Vector2) -> pygame.Vector2:
    """
    Apply jump impulse as an instantaneous upward delta-v.
    Returns a new Vector2 (does not mutate input).
    """
    v = pygame.Vector2(velocity)
    v.y -= JUMP_VELOCITY_PX_PER_S
    return v


def apply_linear_friction(velocity: pygame.Vector2, mu: pygame.Vector2, dt: float) -> pygame.Vector2:
    """
    Linear drag model on X only:
        dv/dt = -mu * v  ->  v(t+dt) = v(t) * exp(-mu*dt)
    mu has units of 1/second.

    Returns a new Vector2 (does not mutate input).
    """
    v = pygame.Vector2(velocity)
    if dt == 0:
        return v
    v.x *= math.exp(-mu.x * dt)
    v.y *= math.exp(-mu.y * dt)
    return v


#Mathematical utilities
def solve_quadratic_smallest_positive(a: float, b: float, c: float):
    """
    Solve a*t^2 + b*t + c = 0 and return the smallest t >= 0 (if any).
    Returns None if no non-negative real solution exists.
    """
    eps = 1e-12

    if abs(a) < eps:
        # linear: b*t + c = 0
        if abs(b) < eps:
            return None
        t = -c / b
        return t if t >= 0 else None

    disc = b * b - 4 * a * c
    if disc < 0:
        return None

    sqrt_disc = math.sqrt(disc)
    t1 = (-b - sqrt_disc) / (2 * a)
    t2 = (-b + sqrt_disc) / (2 * a)

    candidates = [t for t in (t1, t2) if t >= 0]
    if not candidates:
        return None
    return min(candidates)


def integrate_const_accel(pos: pygame.Vector2, vel: pygame.Vector2, accel: pygame.Vector2, dt: float):
    """
    Constant-acceleration integration:
      pos <- pos + vel*dt + 0.5*accel*dt^2
      vel <- vel + accel*dt
    Returns (pos_new, vel_new).
    """
    p = pygame.Vector2(pos)
    v = pygame.Vector2(vel)
    a = pygame.Vector2(accel)

    p_new = p + v * dt + 0.5 * a * dt * dt
    v_new = v + a * dt
    return p_new, v_new


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))
