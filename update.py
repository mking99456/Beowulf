# update.py
import pygame
import Utilities.physics as physics
from Config.config import WORLD

REST_EPS = 1e-3
MAX_COLLISIONS_PER_FRAME = 4
TIME_EPS = 1e-9
PLATFORM_POSITION_TOLERANCE = 2.0
PLATFORM_CONTACT_EPS = 1e-6
WALL_CONTACT_EPS = 1e-6

def get_supporting_platform(
    pos: pygame.Vector2,
    extent_x: float,
    extent_y: float,
    platforms,
):
    """
    Return the platform currently supporting the player, or None.
    """
    if platforms is None:
        return None

    player_left = pos.x
    player_right = pos.x + extent_x
    player_bottom = pos.y + extent_y

    for platform in platforms:
        horizontal_overlap = (
            player_right > platform.rect.left
            and player_left < platform.rect.right
        )

        surface_penetration = (
            player_bottom - float(platform.rect.top)
        )

        touching_platform_top = (
            -PLATFORM_CONTACT_EPS
            <= surface_penetration
            <= PLATFORM_POSITION_TOLERANCE
        )

        if horizontal_overlap and touching_platform_top:
            return platform

    return None

def _will_cross_ground(pos, vel, ay, dt, ground_y, extent_y) -> bool:
    bottom0 = pos.y + extent_y
    bottom1 = bottom0 + vel.y * dt + 0.5 * ay * dt * dt
    return bottom0 < ground_y and bottom1 >= ground_y

def _toi_ground_quadratic(pos: pygame.Vector2, vel: pygame.Vector2, ay: float, t_max: float, ground_y: float, extent_y: float):
    """
    Solve for t in [0, t_max] where bottom hits ground:
      (pos.y + extent_y) + vel.y*t + 0.5*ay*t^2 = ground_y
    """
    bottom0 = pos.y + extent_y
    # 0.5*ay*t^2 + vel.y*t + (bottom0 - ground_y) = 0
    a = 0.5 * ay
    b = vel.y
    c = bottom0 - ground_y

    t = physics.solve_quadratic_smallest_positive(a, b, c)
    if t is None or t > t_max:
        return None
    return t

def _toi_platform_quadratic(
    pos: pygame.Vector2,
    vel: pygame.Vector2,
    ay: float,
    t_max: float,
    extent_x: float,
    extent_y: float,
    platforms,
):
    """
    Find the earliest one-way platform-top collision during [0, t_max].

    Returns:
        (t_hit, platform)

    If no platform is hit:
        (None, None)
    """
    if platforms is None or len(platforms) == 0:
        return None, None

    bottom0 = pos.y + extent_y
    bottom1 = (
        bottom0
        + vel.y * t_max
        + 0.5 * ay * t_max * t_max
    )

    earliest_t = None
    earliest_platform = None

    for platform in platforms:
        
        #First check if platform is horizontally reachable; otherwise don't bother solving
        x_end = pos.x + vel.x * t_max

        swept_left = min(pos.x, x_end)
        swept_right = max(
            pos.x + extent_x,
            x_end + extent_x,
        )

        if (
            swept_right <= platform.rect.left
            or swept_left >= platform.rect.right
        ):
            continue

        platform_top = float(platform.rect.top)

        # One-way platform:
        # the player must begin strictly above the platform.
        #
        # Resting contact is handled separately, so do not accept a
        # t = 0 collision here.
        if bottom0 >= platform_top - PLATFORM_CONTACT_EPS:
            continue

        # Cheap early-out: the player's bottom does not reach this
        # platform during the remaining timestep.
        if bottom1 < platform_top:
            continue

        # Solve:
        #
        # bottom0 + vy*t + 0.5*ay*t^2 = platform_top
        a = 0.5 * ay
        b = vel.y
        c = bottom0 - platform_top

        t_hit = physics.solve_quadratic_smallest_positive(
            a,
            b,
            c,
        )

        if t_hit is None:
            continue

        if t_hit > t_max:
            continue

        # Require downward motion at impact.
        impact_vy = vel.y + ay * t_hit

        if impact_vy <= 0:
            continue

        # Horizontal velocity is constant during this integration step.
        x_at_hit = pos.x + vel.x * t_hit

        player_left = x_at_hit
        player_right = x_at_hit + extent_x

        horizontal_overlap = (
            player_right > platform.rect.left
            and player_left < platform.rect.right
        )

        if not horizontal_overlap:
            continue

        if earliest_t is None or t_hit < earliest_t:
            earliest_t = t_hit
            earliest_platform = platform

    return earliest_t, earliest_platform


def _will_cross_wall(pos: pygame.Vector2, vel: pygame.Vector2, dt: float, x_min: float, x_max: float) -> bool:
    """
    Cheap predicate: check if x would exit [x_min, x_max] after dt with constant vel.x.
    """
    x1 = pos.x + vel.x * dt
    return (x1 < x_min) or (x1 > x_max)

def _resolve_resting_wall_contact(
    pos: pygame.Vector2,
    vel: pygame.Vector2,
    x_min: float,
    x_max: float,
    *,
    tolerance: float = 1e-6,
) -> tuple[pygame.Vector2, pygame.Vector2]:
    pos = pygame.Vector2(pos)
    vel = pygame.Vector2(vel)

    if pos.x <= x_min + tolerance:
        pos.x = x_min

        if vel.x < 0:
            vel.x = 0.0

    elif pos.x >= x_max - tolerance:
        pos.x = x_max

        if vel.x > 0:
            vel.x = 0.0

    return pos, vel

def _toi_wall_linear(pos: pygame.Vector2, vel: pygame.Vector2, t_max: float, x_min: float, x_max: float):
    """
    Linear TOI to either wall:
      pos.x + vel.x*t = x_min or x_max
    Return (t_hit, which), where which in {"left","right"}.
    """
    if vel.x == 0:
        return None, None

    candidates = []

    if vel.x < 0:
        # heading left: hit x_min
        t = (x_min - pos.x) / vel.x  # vel.x negative -> positive t if crossing
        if 0 <= t <= t_max:
            candidates.append((t, "left"))

    if vel.x > 0:
        # heading right: hit x_max
        t = (x_max - pos.x) / vel.x
        if 0 <= t <= t_max:
            candidates.append((t, "right"))

    if not candidates:
        return None, None

    return min(candidates, key=lambda p: p[0])

def _reflect_vertical_velocity(
    velocity: pygame.Vector2,
    restitution: float,
    resting_velocity_threshold: float,
) -> tuple[pygame.Vector2, bool]:
    """
    Reflect vertical velocity after hitting a horizontal surface.

    Returns:
        reflected velocity
        whether the object should enter resting contact
    """
    velocity = pygame.Vector2(velocity)

    reflected_speed = velocity.y * restitution

    if reflected_speed < resting_velocity_threshold:
        velocity.y = 0.0
        resting = True
    else:
        velocity.y = -reflected_speed
        resting = False

    return velocity, resting

def update_player(player, intent, dt, ground_y, world_width, platforms,physics_profile):
    """
    - Intent acts as acceleration (ground vs air).
    - Drag uses physics_profile.ground_friction on ground, physics_profile.air_friction in air (Vector2 mu).
    - Jump is impulse.
    - Gravity is constant acceleration in y for TOI integration.
    - Collisions: quadratic TOI for ground; linear TOI for walls (x).
    """

    # ------------------------------------
    # Conversion of physics to pixel units
    # ------------------------------------

    meters_to_pixels = WORLD.meters_to_pixels

    gravity_px_per_s2 = (
        physics_profile.gravity
        * meters_to_pixels
    )

    jump_velocity_px_per_s = (
        physics_profile.jump_velocity
        * meters_to_pixels
    )

    max_speed_px_per_s = (
        physics_profile.max_speed
        * meters_to_pixels
    )

    move_accel_ground_px_per_s2 = (
        physics_profile.move_accel_ground
        * meters_to_pixels
    )

    move_accel_air_px_per_s2 = (
        physics_profile.move_accel_air
        * meters_to_pixels
    )

    # ----------------------------
    # Velocity update (input, drag, jump)
    # ----------------------------
    v = pygame.Vector2(player.get_velocity())
    pos = pygame.Vector2(player.get_position())

    extent_x = float(player.avatar_extent.x)
    extent_y = float(player.avatar_extent.y)

    supporting_platform = get_supporting_platform(
        pos,
        extent_x,
        extent_y,
        platforms,
    )

    touching_ground = (
        pos.y + extent_y
        >= ground_y - PLATFORM_CONTACT_EPS
    )

    not_separating = v.y >= -REST_EPS

    grounded = (
        not_separating
        and (
            touching_ground
            or supporting_platform is not None
        )
    )

    move_accel_px_per_s2 = move_accel_ground_px_per_s2 if grounded else move_accel_air_px_per_s2

    # Player intent as acceleration
    intent_dir = pygame.Vector2(intent.move_dir.x, intent.move_dir.y if physics_profile.enable_vertical_intent else 0.0)
    if intent_dir.length_squared() > 0:
        v = physics.apply_acceleration(v, intent_dir, move_accel_px_per_s2, dt, normalize_direction=True)

    # Drag (mu is 1/s per component)
    if grounded:
        mu = pygame.Vector2(physics_profile.ground_friction, 0.0)
    else:
        mu = pygame.Vector2(physics_profile.air_friction, physics_profile.air_friction)
    v = physics.apply_linear_friction(v, mu, dt)

    # Clamp speeds
    v.x = physics.clamp(v.x, -max_speed_px_per_s, max_speed_px_per_s)
    if physics_profile.enable_vertical_intent:
        v.y = physics.clamp(v.y, -max_speed_px_per_s, max_speed_px_per_s)

    # Jump impulse
    if intent.jump_pressed and (physics_profile.allow_midair_jump or grounded):
        v = physics.jump(v, jump_velocity_px_per_s)

    # ----------------------------
    # TOI integration with collisions
    # ----------------------------
    accel = pygame.Vector2(0.0, gravity_px_per_s2)

    # Walls define allowed x range for the *left* of the avatar
    x_min = 0.0
    x_max = float(world_width) - extent_x

    #Make sure we can't go through walls
    # Left-wall resting contact
    if pos.x <= x_min + WALL_CONTACT_EPS:
        pos.x = x_min

        if v.x < 0:
            v.x = 0.0

    # Right-wall resting contact
    elif pos.x >= x_max - WALL_CONTACT_EPS:
        pos.x = x_max

        if v.x > 0:
            v.x = 0.0

    # ---- Ground constraint pre-pass (fix sinking at rest) ----
    bottom0 = pos.y + extent_y

    if bottom0 >= ground_y:
        # Snap out of penetration/contact
        pos.y = ground_y - extent_y

        # If moving into the ground (downward) or essentially resting, cancel vertical motion.
        # This models the normal force opposing gravity at rest.
        if v.y >= -REST_EPS:
            v.y = 0.0
            accel.y = 0.0

    # Supporting platform
    supporting_platform = get_supporting_platform(
        pos,
        extent_x,
        extent_y,
        platforms,
    )

    if supporting_platform is not None and v.y >= -REST_EPS:
        pos.y = supporting_platform.rect.top - extent_y
        v.y = 0.0

        # The platform's normal force cancels gravity while resting.
        accel.y = 0.0

    #Resolve walls before event loop
    pos, v = _resolve_resting_wall_contact(
        pos,
        v,
        x_min,
        x_max,
    )

    # Fast early-out: if no collisions possible this frame, integrate once and return
        # Determine whether the expensive ground/wall TOI solver is needed

    # Use common pos/vel variables for both integration paths so that
    # platform resolution always runs afterwards.
    vel = pygame.Vector2(v)
    # Unified collision loop
        # Expensive path: resolve global floor/wall collisions with TOI.
    t_left = dt

    for _ in range(MAX_COLLISIONS_PER_FRAME):
        t_ground = None

        if _will_cross_ground(
            pos,
            vel,
            accel.y,
            t_left,
            ground_y,
            extent_y,
        ):
            t_ground = _toi_ground_quadratic(
                pos,
                vel,
                accel.y,
                t_left,
                ground_y,
                extent_y,
            )

        t_wall = None
        which_wall = None

        if (WORLD.walls_on):
            t_wall, which_wall = _toi_wall_linear(
                pos,
                vel,
                t_left,
                x_min,
                x_max,
            )

        t_platform, platform = _toi_platform_quadratic(
            pos=pos,
            vel=vel,
            ay=accel.y,
            t_max=t_left,
            extent_x=extent_x,
            extent_y=extent_y,
            platforms=platforms,
        )

        # Choose the earliest collision.
        candidates = []

        if t_ground is not None:
            candidates.append(
                (t_ground, "ground", None)
            )

        if t_wall is not None:
            candidates.append(
                (t_wall, which_wall, None)
            )

        if t_platform is not None:
            candidates.append(
                (t_platform, "platform", platform)
            )

        if not candidates:
            # No collision during the remaining timestep.
            pos, vel = physics.integrate_const_accel(
                pos,
                vel,
                accel,
                t_left,
            )
            t_left = 0.0
            break

        # Advance exactly to the collision.
        t_event, event, event_object = min(
            candidates,
            key=lambda candidate: candidate[0],
        )

        if t_event <= TIME_EPS:
            if event == "ground":
                pos.y = ground_y - extent_y

                if vel.y > 0:
                    vel.y = 0.0

                accel.y = 0.0

            elif event == "platform":
                pos.y = event_object.rect.top - extent_y

                if vel.y > 0:
                    vel.y = 0.0

                accel.y = 0.0

            # Once the inward velocity has been removed, integrate the
            # remaining time. Vertical motion can continue along a wall.
            pos, vel = physics.integrate_const_accel(
                pos,
                vel,
                accel,
                t_left,
            )

            t_left = 0.0
            break

        pos, vel = physics.integrate_const_accel(
            pos,
            vel,
            accel,
            t_event,
        )

        t_left -= t_event

        # Resolve the collision.
        if event == "ground":
            pos.y = ground_y - extent_y

            vel, resting = _reflect_vertical_velocity(
                vel,
                physics_profile.collision_restitution,
                physics_profile.resting_velocity_threshold
            )

            if resting:
                accel.y = 0.0

        elif event == "platform":
            platform = event_object

            pos.y = platform.rect.top - extent_y

            restitution = platform.restitution

            if restitution is None:
                restitution = physics_profile.collision_restitution

            vel, resting = _reflect_vertical_velocity(
                vel,
                restitution,
                physics_profile.resting_velocity_threshold
            )

            if resting:
                # Treat the platform as supporting the player during the
                # remainder of this frame.
                accel.y = 0.0

        elif event == "left":
            pos.x = x_min
            vel.x = (
                -vel.x
                * physics_profile.collision_restitution
            )

        elif event == "right":
            pos.x = x_max
            vel.x = (
                -vel.x
                * physics_profile.collision_restitution
            )

        if t_left <= TIME_EPS:
            break

    # Commit the result from either integration path.
    player.set_position(pos)
    player.set_velocity(vel)

    # Defensive synchronization. This may be redundant if set_position()
    # already calls sync_sprite().
    #player.sync_sprite()
