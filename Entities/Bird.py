# Entities/Bird.py

import pygame

from Entities.Avatar import InGameObject, Geometry


class Bird(InGameObject):
    def __init__(
        self,
        name,
        position,
        flee_speed=250.0,
        flee_duration=2.0,
        guard_radius=60.0,
        dangerous_until_scared=False,
    ):
        super().__init__(
            name=name,
            position=position,
            geometry=Geometry(
                shape_type="circle",
                width=30,
                height=25,
                color=(
                    "purple"
                    if dangerous_until_scared
                    else "deepskyblue"
                ),
            ),
            kind="creature",
        )

        self.scared = False

        self.flee_speed = flee_speed
        self.flee_duration = flee_duration
        self.flee_time_remaining = 0.0

        self.guard_radius = guard_radius

        self.velocity = pygame.Vector2(0, 0)
        self.is_dangerous = bool(dangerous_until_scared)

    def react_to_bark(self, bark_origin):
        """
        Start flying away from the bark.
        """

        if self.scared:
            return

        self.scared = True
        self.is_dangerous = False
        if self.geometry.color != "deepskyblue":
            self.geometry.color = "deepskyblue"
            self.rebuild_sprite()
        self.flee_time_remaining = self.flee_duration

        # Flee horizontally away from the dog and upward.
        direction_x = (
            1
            if self.rect.centerx >= bark_origin.x
            else -1
        )

        direction = pygame.Vector2(
            direction_x,
            -0.6,
        ).normalize()

        self.velocity = direction * self.flee_speed

    def update(self, dt):
        """
        Creature updates independently of the dog's action state.
        """

        if self.flee_time_remaining <= 0:
            return

        step = min(dt, self.flee_time_remaining)

        self.set_position(
            self.position + self.velocity * step
        )

        self.flee_time_remaining -= step

    def is_guarding(self, item) -> bool:
        """
        An unscared bird blocks collection of nearby items.
        """

        if self.scared:
            return False

        displacement = (
            pygame.Vector2(self.rect.center)
            - pygame.Vector2(item.rect.center)
        )

        return (
            displacement.length_squared()
            <= self.guard_radius ** 2
        )