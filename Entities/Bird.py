# Entities/Bird.py

import pygame

from Entities.Avatar import InGameObject, Geometry
from Entities.bird_art import bluebird_stand_art, bluebird_fly_art
from Utilities.animation import AnimationClip, AnimationController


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

class Bluebird(Bird):
    """Harmless bluebird: stand (panel 1), fly away (panels 2–5)."""

    def __init__(
        self,
        name,
        position,
        flee_speed=250.0,
        flee_duration=2.0,
        guard_radius=60.0,
    ):
        super().__init__(
            name=name,
            position=position,
            flee_speed=flee_speed,
            flee_duration=flee_duration,
            guard_radius=guard_radius,
            dangerous_until_scared=False,
        )
        self._stand_art = bluebird_stand_art()
        self._fly_art = bluebird_fly_art()
        self.facing_direction = 1
        self._visual_key = None
        self.animator = AnimationController()
        self.animator.add(
            "stand",
            AnimationClip(list(self._stand_art[0]), fps=1.0, loop=True),
        )
        self.animator.add(
            "fly",
            AnimationClip(list(self._fly_art[0]), fps=8.0, loop=True),
        )
        self.animator.play("stand")
        self._set_animation_frame()

    def sync_sprite(self):
        """Keep the visual bird centered on its original 30x25 body."""
        center = (
            round(self.position.x + self.avatar_extent.x / 2),
            round(self.position.y + self.avatar_extent.y / 2),
        )
        self.rect = self.image.get_rect(center=center)

    def _set_animation_frame(self):
        clip_name = self.animator.current_name
        frame = self.animator.frame_index
        direction = 1 if self.facing_direction >= 0 else -1
        key = (clip_name, frame, direction)
        if key != self._visual_key:
            art = self._fly_art if clip_name == "fly" else self._stand_art
            if direction > 0:
                self.image = art[0][frame]
                self.mask = art[2][frame]
            else:
                self.image = art[1][frame]
                self.mask = art[3][frame]
            self._visual_key = key
        self.sync_sprite()

    def react_to_bark(self, bark_origin):
        if self.scared:
            return
        super().react_to_bark(bark_origin)
        self.facing_direction = 1 if self.velocity.x >= 0 else -1
        self.animator.play("fly", restart=True)
        self._set_animation_frame()

    def update(self, dt):
        super().update(dt)
        self.animator.update(dt)
        self._set_animation_frame()
        if self.scared and self.flee_time_remaining <= 0.0:
            self.kill()
