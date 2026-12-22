# Entities/Enemy.py

import pygame
from functools import lru_cache
from pathlib import Path

from Utilities.animation import (
    AnimationClip,
    AnimationController,
    load_horizontal_spritesheet,
)

from Entities.Avatar import (
    InGameObject,
    Geometry,
)

from Config.item_assets import load_equipment_image


# Each source frame is 217 x 231 pixels (three frames, left to right).
GOOSE_SPRITESHEET = (
    Path(__file__).resolve().parents[1]
    / "Image" / "Sprite" / "Patroling_goose.png"
)
GOOSE_SIZE = (100, 106)
GOOSE_FPS = 6.0

# Head positions relative to the 100x106 displayed
# goose frames, for the original right-facing artwork.
GOOSE_HEAD_POINTS = [
    (56, 28),
    (56, 28),
    (56, 28),
]

# Helmet size and the attachment point within
# the helmet image.
GOOSE_HELMET_SIZE = (132, 84)
GOOSE_HELMET_MOUNT = (66, 58)


@lru_cache(maxsize=1)
def _load_goose_art():
    """Load, scale and flip goose frames just once for all patrollers."""
    source_frames = load_horizontal_spritesheet(
        GOOSE_SPRITESHEET,
        frame_width=217,
        frame_height=231,
        frame_count=3,
    )
    right_frames = tuple(
        pygame.transform.scale(frame, GOOSE_SIZE)
        for frame in source_frames
    )
    left_frames = tuple(
        pygame.transform.flip(frame, True, False)
        for frame in right_frames
    )
    right_masks = tuple(
        pygame.mask.from_surface(frame) for frame in right_frames
    )
    left_masks = tuple(
        pygame.mask.from_surface(frame) for frame in left_frames
    )
    return right_frames, left_frames, right_masks, left_masks

@lru_cache(maxsize=1)
def _load_goose_helmet():
    """
    Load the existing moon helmet, rotate it so the
    orange part sits over the goose's neck, then
    scale it and prepare right/left-facing versions.
    """

    source_image, _ = load_equipment_image(
        "moon_helmet"
    )

    # Rotate first, then scale.
    # If the orange part ends up on the wrong side,
    # change -90 to +90.
    rotated = pygame.transform.rotate(
        source_image,
        +90,
    )

    right_image = pygame.transform.scale(
        rotated,
        GOOSE_HELMET_SIZE,
    )

    left_image = pygame.transform.flip(
        right_image,
        True,
        False,
    )

    return right_image, left_image

class PatrolEnemy(InGameObject):
    """A goose patrolling between world-space left-edge coordinates.

    position and patrol bounds retain the old 42 x 42 logical enemy
    coordinates, so existing levels place the goose's FEET correctly.
    The visible, collidable goose artwork is larger and extends upward.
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
        wear_helmet=False,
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
        self.speed = float(speed)
        self.direction = 1 if direction >= 0 else -1
        self.is_dangerous = True
        self.wear_helmet = bool(wear_helmet)
        self._helmet_images = (
            _load_goose_helmet()
            if self.wear_helmet
            else None
        )

        (
            self._right_frames,
            self._left_frames,
            self._right_masks,
            self._left_masks,
        ) = _load_goose_art()

        self.animator = AnimationController()
        self.animator.add(
            "walk",
            AnimationClip(
                frames=list(self._right_frames),
                fps=GOOSE_FPS,
                loop=True,
            ),
        )
        self.animator.play("walk")
        self._visual_key = None
        self._set_animation_frame()

    def sync_sprite(self):
        """Anchor goose feet to the bottom-center of the 42px body."""
        feet = (
            round(self.position.x + self.avatar_extent.x / 2),
            round(self.position.y + self.avatar_extent.y),
        )
        self.rect = self.image.get_rect(midbottom=feet)

    def _set_animation_frame(self):
        frame_number = self.animator.frame_index
        facing = 1 if self.direction >= 0 else -1
        key = (frame_number, facing)

        if key != self._visual_key:
            if facing > 0:
                self.image = self._right_frames[frame_number]
                self.mask = self._right_masks[frame_number]
            else:
                self.image = self._left_frames[frame_number]
                self.mask = self._left_masks[frame_number]
            self._visual_key = key

        self.sync_sprite()

    def draw_overlay(self, screen, screen_rect):
        """
        Draw the optional helmet over the goose.

        screen_rect is already camera-adjusted.
        The helmet does not affect the goose's
        collision mask.
        """

        if self._helmet_images is None:
            return

        # --------------------------------------------
        # Determine current facing direction
        # --------------------------------------------

        facing_right = self.direction >= 0

        helmet = self._helmet_images[
            0 if facing_right else 1
        ]

        # --------------------------------------------
        # Get the current frame's head position
        # --------------------------------------------

        frame_index = self.animator.frame_index

        head_x, head_y = GOOSE_HEAD_POINTS[
            frame_index
        ]

        mount_x, mount_y = GOOSE_HELMET_MOUNT

        # Mirror both points when facing left.
        if not facing_right:
            head_x = (
                self.image.get_width() - 1 - head_x
            )

            mount_x = (
                helmet.get_width() - 1 - mount_x
            )

        # --------------------------------------------
        # Draw helmet at the head attachment
        # --------------------------------------------

        helmet_x = (
            screen_rect.left
            + head_x
            - mount_x
        )

        helmet_y = (
            screen_rect.top
            + head_y
            - mount_y
        )

        screen.blit(
            helmet,
            (
                round(helmet_x),
                round(helmet_y),
            ),
        )

    def update(self, dt, player=None):
        """Patrol, animate, and face in the current direction."""
        x = self.position.x + self.direction * self.speed * dt

        if x >= self.patrol_max_x:
            x = self.patrol_max_x
            self.direction = -1
        elif x <= self.patrol_min_x:
            x = self.patrol_min_x
            self.direction = 1

        self.set_position((x, self.position.y))
        self.animator.update(dt)
        self._set_animation_frame()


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