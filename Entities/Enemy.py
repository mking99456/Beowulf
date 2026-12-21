# Entities/Enemy.py

import pygame

from Entities.Avatar import (
    InGameObject,
    Geometry,
)


class PatrolEnemy(InGameObject):
    """
    Enemy that moves horizontally between two x coordinates.

    Patrol bounds are world-space coordinates for the
    enemy's left edge.

    The y coordinate stays fixed.
    """

    def __init__(
        self,
        name,
        position,
        *,
        patrol_min_x,
        patrol_max_x,
        speed=110.0,
        direction=1,
    ):
        if patrol_min_x >= patrol_max_x:
            raise ValueError(
                "patrol_min_x must be less than patrol_max_x"
            )

        if not patrol_min_x <= position[0] <= patrol_max_x:
            raise ValueError(
                "Enemy starting x must be inside patrol bounds"
            )

        super().__init__(
            name=name,
            position=position,
            geometry=Geometry(
                shape_type="circle",
                width=42,
                height=42,
                color="orangered",
            ),
            kind="enemy",
        )

        self.patrol_min_x = float(patrol_min_x)
        self.patrol_max_x = float(patrol_max_x)

        # Movement speed in pixels per second.
        self.speed = float(speed)

        self.direction = (
            1 if direction >= 0 else -1
        )

        self.is_dangerous = True

    def update(self, dt, player=None):
        """
        Move horizontally and reverse at patrol boundaries.
        """

        x = (
            self.position.x
            + self.direction * self.speed * dt
        )

        if x >= self.patrol_max_x:
            x = self.patrol_max_x
            self.direction = -1

        elif x <= self.patrol_min_x:
            x = self.patrol_min_x
            self.direction = 1

        self.set_position(
            (x, self.position.y)
        )


class HomingEnemy(InGameObject):
    """
    Enemy that approaches Beowulf when nearby.

    Barking causes the enemy to flee and become harmless.
    After fleeing for a fixed duration, it disappears.
    """

    def __init__(
        self,
        name,
        position,
        *,
        speed=160.0,
        detection_radius=500.0,
        flee_speed=350.0,
        flee_duration=1.5,
        scareable_by_bark=True,
    ):
        super().__init__(
            name=name,
            position=position,
            geometry=Geometry(
                shape_type="circle",
                width=42,
                height=42,
                color=(
                    "purple"
                    if scareable_by_bark
                    else "black"
                ),
            ),
            kind="enemy",
        )

        self.speed = float(speed)
        self.detection_radius = float(
            detection_radius
        )

        self.flee_speed = float(flee_speed)
        self.flee_duration = float(flee_duration)

        self.flee_time_remaining = 0.0

        self.flee_direction = pygame.Vector2(
            0, 0
        )

        self.scared = False
        self.is_dangerous = True
        self.scareable_by_bark = bool(scareable_by_bark)

    def react_to_bark(self, bark_origin):
        """
        Transition from chasing to fleeing.

        The caller checks bark range before calling this.
        Return True if the bark triggers a new reaction.
        """

        if self.scared or not self.scareable_by_bark:
            return False

        away = (
            pygame.Vector2(self.rect.center)
            - pygame.Vector2(bark_origin)
        )

        if away.length_squared() == 0:
            away = pygame.Vector2(
                1, -0.5
            )

        self.flee_direction = away.normalize()

        self.scared = True
        self.is_dangerous = False
        self.geometry.color = "lightgreen"
        self.rebuild_sprite()

        self.flee_time_remaining = (
            self.flee_duration
        )

        return True

    def update(self, dt, player=None):
        """
        Update fleeing or pursuit behavior.
        """

        # ------------------------------------------
        # Fleeing behavior
        # ------------------------------------------

        if self.scared:
            step_time = min(
                dt,
                self.flee_time_remaining,
            )

            self.set_position(
                self.position
                + self.flee_direction
                * self.flee_speed
                * step_time
            )

            self.flee_time_remaining -= dt

            if self.flee_time_remaining <= 0:
                # Remove enemy from all sprite groups.
                self.kill()

            return

        # ------------------------------------------
        # Homing behavior
        # ------------------------------------------

        if player is None:
            return

        # Target the player's fixed physics body,
        # not the center of the animated image.
        player_center = (
            pygame.Vector2(player.position)
            + player.avatar_extent / 2
        )

        to_player = (
            player_center
            - pygame.Vector2(self.rect.center)
        )

        distance = to_player.length()

        if distance == 0:
            return

        if distance > self.detection_radius:
            return

        # Advance toward the player without
        # overshooting the target in one update.
        step = min(
            self.speed * dt,
            distance,
        )

        displacement = (
            to_player * (step / distance)
        )

        self.set_position(
            self.position + displacement
        )