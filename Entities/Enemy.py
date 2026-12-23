# Entities/Enemy.py

import pygame
from enum import Enum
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
from Entities.bird_art import (
    GOOSE_WALK_SIZE,
    GOOSE_FLY_SIZE,
    goose_walk_art,
    goose_stand_art,
    goose_home_art,
    american_flee_art,
)


class GooseSpecies(str, Enum):
    AMERICAN = "american"
    CANADA = "canada"


def resolve_goose_species(species=None, scareable_by_bark=None):
    """Keep existing HomingEnemy(scareable_by_bark=False) levels working."""
    if species is None:
        return (
            GooseSpecies.CANADA
            if scareable_by_bark is False
            else GooseSpecies.AMERICAN
        )

    resolved = GooseSpecies(species)
    if (scareable_by_bark is not None and
            bool(scareable_by_bark) != (resolved is GooseSpecies.AMERICAN)):
        raise ValueError("Goose species and scareable_by_bark disagree")
    return resolved


class GooseTraits:
    """Species defines bark response; guarding is an optional individual role."""

    def configure_goose(self, species, guarded_item=None):
        self.species = GooseSpecies(species)
        self.scareable_by_bark = self.species is GooseSpecies.AMERICAN
        if guarded_item is not None and not self.scareable_by_bark:
            raise ValueError("Only American geese may guard collectibles")
        self.guarded_item = guarded_item

    def is_guarding(self, item):
        return self.guarded_item is item and not self.scared


# Display and animation rates. Artwork dimensions and species-specific
# source filenames are centralized in Entities/bird_art.py.
GOOSE_SIZE = GOOSE_WALK_SIZE
GOOSE_FLIGHT_SIZE = GOOSE_FLY_SIZE
GOOSE_FPS = 6.0
GOOSE_STAND_FPS = 3.0
GOOSE_HOME_FPS = 6.0
GOOSE_FLIGHT_FPS = 8.0

# Goose head attachment points in the 100x106 walking / standing images.
# The Canada goose has a longer neck and needs its own anchor.
GOOSE_HEAD_POINTS = [(56, 28)] * 3            # American
CANADA_GOOSE_HEAD_POINTS = [(65, 28)] * 3     # Canada

# Preserve the tuned, rotated moon helmet from the current snapshot.
GOOSE_HELMET_SIZE = (132, 84)
GOOSE_HELMET_MOUNT = (66, 58)
GOOSE_FLIGHT_HEAD_POINTS = [(56, 10)] * 6
GOOSE_FLIGHT_HELMET_SIZE = (90, 57)
GOOSE_FLIGHT_HELMET_MOUNT = (45, 40)

# The two homing frames have different head heights.
# Coordinates refer to the existing 120 x 73 flying sprite canvas.
GOOSE_HOME_HEAD_POINTS = [(102, 12), (106, 32)]
GOOSE_HOME_HELMET_SIZE = (68, 46)
GOOSE_HOME_HELMET_MOUNT = (34, 29)


@lru_cache(maxsize=1)
def _load_goose_helmet():
    """
    Load the existing moon helmet and prepare
    right-facing and left-facing versions.
    """
    source_image, _ = load_equipment_image(
        "moon_helmet"
    )
    rotated = pygame.transform.rotate(source_image, +90)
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


@lru_cache(maxsize=1)
def _load_goose_flight_helmet():
    """A smaller version of the same helmet for the flying silhouette."""
    right, left = _load_goose_helmet()
    return (
        pygame.transform.scale(right, GOOSE_FLIGHT_HELMET_SIZE),
        pygame.transform.scale(left, GOOSE_FLIGHT_HELMET_SIZE),
    )


@lru_cache(maxsize=1)
def _load_homing_goose_helmet():
    """Prepare smaller, cached helmet overlays for a homing goose."""
    right, left = _load_goose_helmet()
    return (
        pygame.transform.scale(right, GOOSE_HOME_HELMET_SIZE),
        pygame.transform.scale(left, GOOSE_HOME_HELMET_SIZE),
    )


class PatrolEnemy(GooseTraits, InGameObject):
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
        species="canada",
        guarded_item=None,
        stationary=False,
        flee_speed=360.0,
        flee_duration=1.2,
        flee_upward_bias=0.25,
        takeoff_delay=0.0,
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
        self.scared = False
        self.configure_goose(species, guarded_item)
        self.stationary = bool(stationary)
        self.flee_speed = float(flee_speed)
        self.flee_duration = float(flee_duration)
        self.flee_time_remaining = 0.0
        self.flee_direction = pygame.Vector2(0, 0)
        self.flee_upward_bias = float(flee_upward_bias)
        self.takeoff_delay = max(0.0, float(takeoff_delay))
        self.takeoff_remaining = 0.0
        self.wear_helmet = bool(wear_helmet)
        self._helmet_images = (
            _load_goose_helmet()
            if self.wear_helmet
            else None
        )
        self._flight_helmet_images = (
            _load_goose_flight_helmet()
            if self.wear_helmet and self.species is GooseSpecies.AMERICAN
            else None
        )

        (
            self._right_frames,
            self._left_frames,
            self._right_masks,
            self._left_masks,
        ) = goose_walk_art(self.species.value)
        self._stand_art = goose_stand_art(self.species.value)
        self._flight_art = (
            american_flee_art()
            if self.species is GooseSpecies.AMERICAN
            else None
        )

        self.animator = AnimationController()
        self.animator.add(
            "walk",
            AnimationClip(
                frames=list(self._right_frames),
                fps=GOOSE_FPS,
                loop=True,
            ),
        )
        self.animator.add(
            "stand",
            AnimationClip(
                frames=list(self._stand_art[0]),
                fps=GOOSE_STAND_FPS,
                loop=True,
            ),
        )
        if self._flight_art is not None:
            self.animator.add(
                "fly",
                AnimationClip(
                    frames=list(self._flight_art[0]),
                    fps=GOOSE_FLIGHT_FPS,
                    loop=True,
                ),
            )
        self.animator.play(
            "stand" if self.stationary or self.speed == 0 else "walk"
        )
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
        animation = self.animator.current_name
        key = (animation, frame_number, facing)

        if key != self._visual_key:
            if animation == "fly":
                frames = self._flight_art
            elif animation == "stand":
                frames = self._stand_art
            else:
                frames = (
                    self._right_frames,
                    self._left_frames,
                    self._right_masks,
                    self._left_masks,
                )

            if facing > 0:
                self.image = frames[0][frame_number]
                self.mask = frames[2][frame_number]
            else:
                self.image = frames[1][frame_number]
                self.mask = frames[3][frame_number]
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

        flying = self.animator.current_name == "fly"
        helmet_images = (
            self._flight_helmet_images
            if flying and self._flight_helmet_images is not None
            else self._helmet_images
        )
        helmet = helmet_images[0 if facing_right else 1]

        # --------------------------------------------
        # Get the current frame's head position
        # --------------------------------------------

        frame_index = self.animator.frame_index

        if flying:
            head_x, head_y = GOOSE_FLIGHT_HEAD_POINTS[frame_index]
            mount_x, mount_y = GOOSE_FLIGHT_HELMET_MOUNT
        else:
            head_points = (
                CANADA_GOOSE_HEAD_POINTS
                if self.species is GooseSpecies.CANADA
                else GOOSE_HEAD_POINTS
            )
            head_x, head_y = head_points[frame_index]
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

    def react_to_bark(self, bark_origin):
        if self.scared or not self.scareable_by_bark:
            return False

        self.scared = True
        self.is_dangerous = False
        self.flee_time_remaining = self.flee_duration
        self.takeoff_remaining = self.takeoff_delay

        away_x = 1 if self.rect.centerx >= bark_origin.x else -1
        # Different positive biases spread a flock across flight angles.
        self.flee_direction = pygame.Vector2(
            away_x, -self.flee_upward_bias
        ).normalize()
        self.direction = away_x

        # Make every goose harmless as soon as the bark is heard,
        # even when its takeoff is intentionally delayed.
        if self._flight_art is not None and self.takeoff_remaining <= 0:
            self.animator.play("fly", restart=True)
            self._set_animation_frame()
        return True

    def update(self, dt, player=None):
        """Patrol normally; flee and become harmless if frightened."""
        if self.scared:
            # Small stagger creates a fan-shaped flock takeoff.
            # Still harmless during the delay.
            remaining_dt = dt
            if self.takeoff_remaining > 0.0:
                wait = min(remaining_dt, self.takeoff_remaining)
                self.takeoff_remaining -= wait
                remaining_dt -= wait
                if self.takeoff_remaining > 0.0:
                    self.animator.update(wait)
                    self._set_animation_frame()
                    return
                if self._flight_art is not None:
                    self.animator.play("fly", restart=True)

            step = min(remaining_dt, self.flee_time_remaining)
            self.set_position(
                self.position + self.flee_direction * self.flee_speed * step
            )
            self.flee_time_remaining -= step
            self.animator.update(step)
            self._set_animation_frame()
            if self.flee_time_remaining <= 0.0:
                self.kill()
            return

        if self.stationary or self.speed == 0:
            # Stationary geese use their species' standing frames.
            self.animator.update(dt)
            self._set_animation_frame()
            return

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


class AmericanGooseGuardian(PatrolEnemy):
    """A dangerous, stationary American goose guarding one collectible.

    Plays the three standing frames until Beowulf barks within range.
    Then it uses PatrolEnemy's existing bark reaction: become harmless,
    switch to the six-frame flight animation, fly away, and disappear.

    Add to Level.creatures, not Level.enemies, so Game's existing
    collectible-guarding logic continues to work without changes.
    """

    def __init__(
        self,
        name,
        position,
        *,
        guarded_item,
        facing_direction=1,
        flee_speed=320.0,
        flee_duration=1.5,
        wear_helmet=False,
    ):
        if guarded_item is None:
            raise ValueError("An AmericanGooseGuardian requires guarded_item")

        x = float(position[0])
        # Reuse the existing goose animation/mask and bark-flee logic.
        # These nominal patrol bounds satisfy the parent class but the
        # guardian never walks between them.
        super().__init__(
            name=name,
            position=position,
            patrol_min_x=x,
            patrol_max_x=x + 1.0,
            speed=0.0,
            direction=facing_direction,
            wear_helmet=wear_helmet,
            species="american",
            stationary=True,
            guarded_item=guarded_item,
            flee_speed=flee_speed,
            flee_duration=flee_duration,
        )

    def sync_sprite(self):
        """Keep the goose's head at a similar height during takeoff.

        The flight sprite is shorter than the standing sprite. Without
        this correction the flight image drops when the bark switches
        animations, before the goose starts moving upward.
        """
        if (
            getattr(self, "animator", None) is not None
            and self.animator.current_name == "fly"
        ):
            feet_x = round(self.position.x + self.avatar_extent.x / 2)
            feet_y = round(
                self.position.y
                + self.avatar_extent.y
                - (GOOSE_SIZE[1] - GOOSE_FLIGHT_SIZE[1])
            )
            self.rect = self.image.get_rect(midbottom=(feet_x, feet_y))
        else:
            super().sync_sprite()

    def update(self, dt, player=None):
        if self.scared:
            # Parent implements flight, flee timer, and eventual removal.
            super().update(dt, player)
        else:
            # Stand still, but advance the idle animation.
            self.animator.update(dt)
            self._set_animation_frame()


class HomingEnemy(GooseTraits, InGameObject):
    """Airborne goose that homes toward Beowulf and optionally flees on bark.

    The goose species selects the two-frame pursuit animation and bark
    susceptibility. American geese change to their six-frame departure
    animation after a bark; Canada geese cannot be frightened.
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
        scareable_by_bark=None,
        species=None,
        guarded_item=None,
        wear_helmet=False,
    ):
        resolved_species = resolve_goose_species(species, scareable_by_bark)
        super().__init__(
            name=name,
            position=position,
            geometry=Geometry(
                shape_type="circle",
                width=42,
                height=42,
                color="purple" if resolved_species is GooseSpecies.AMERICAN
                      else "black",
            ),
            kind="enemy",
        )
        self.speed = float(speed)
        self.detection_radius = float(detection_radius)
        self.flee_speed = float(flee_speed)
        self.flee_duration = float(flee_duration)
        self.flee_time_remaining = 0.0
        self.flee_direction = pygame.Vector2(0, 0)
        self.scared = False
        self.is_dangerous = True
        self.configure_goose(resolved_species, guarded_item)
        self.wear_helmet = bool(wear_helmet)
        self._helmet_images = (
            _load_homing_goose_helmet() if self.wear_helmet else None
        )

        self._home_art = goose_home_art(self.species.value)
        self._flight_art = (
            american_flee_art()
            if self.species is GooseSpecies.AMERICAN
            else None
        )

        self.facing_direction = 1
        self._visual_key = None
        self.animator = AnimationController()
        self.animator.add(
            "home",
            AnimationClip(
                frames=list(self._home_art[0]),
                fps=GOOSE_HOME_FPS,
                loop=True,
            ),
        )
        if self._flight_art is not None:
            self.animator.add(
                "fly",
                AnimationClip(
                    frames=list(self._flight_art[0]),
                    fps=GOOSE_FLIGHT_FPS,
                    loop=True,
                ),
            )
        self.animator.play("home")
        self._set_animation_frame()

    def sync_sprite(self):
        """Keep the larger animated silhouette centered on the 42x42 body."""
        center = (
            round(self.position.x + self.avatar_extent.x / 2),
            round(self.position.y + self.avatar_extent.y / 2),
        )
        self.rect = self.image.get_rect(center=center)

    def _set_animation_frame(self):
        clip_name = self.animator.current_name
        frame_number = self.animator.frame_index
        direction = 1 if self.facing_direction >= 0 else -1
        key = (clip_name, frame_number, direction)
        if key != self._visual_key:
            art = self._flight_art if clip_name == "fly" else self._home_art
            if direction > 0:
                self.image = art[0][frame_number]
                self.mask = art[2][frame_number]
            else:
                self.image = art[1][frame_number]
                self.mask = art[3][frame_number]
            self._visual_key = key
        self.sync_sprite()

    def _animate(self, dt):
        self.animator.update(dt)
        self._set_animation_frame()

    def draw_overlay(self, screen, screen_rect):
        """Draw a moon helmet over the current homing/fleeing goose frame.

        Anchors are relative to the actual visible sprite canvas. This
        overlay does not change the goose's image, mask, or collision.
        """
        if self._helmet_images is None:
            return

        facing_right = self.facing_direction >= 0
        helmet = self._helmet_images[0 if facing_right else 1]
        frame_index = self.animator.frame_index
        if self.animator.current_name == "fly":
            head_x, head_y = GOOSE_FLIGHT_HEAD_POINTS[frame_index]
        else:
            head_x, head_y = GOOSE_HOME_HEAD_POINTS[frame_index]

        mount_x, mount_y = GOOSE_HOME_HELMET_MOUNT
        if not facing_right:
            head_x = self.image.get_width() - 1 - head_x
            mount_x = helmet.get_width() - 1 - mount_x

        screen.blit(
            helmet,
            (
                round(screen_rect.left + head_x - mount_x),
                round(screen_rect.top + head_y - mount_y),
            ),
        )

    def react_to_bark(self, bark_origin):
        if self.scared or not self.scareable_by_bark:
            return False

        away = (
            pygame.Vector2(self.rect.center)
            - pygame.Vector2(bark_origin)
        )
        if away.length_squared() == 0:
            away = pygame.Vector2(1, -0.5)

        self.flee_direction = away.normalize()
        self.scared = True
        self.is_dangerous = False
        self.flee_time_remaining = self.flee_duration

        if self.flee_direction.x != 0:
            self.facing_direction = (
                1 if self.flee_direction.x > 0 else -1
            )
        if self._flight_art is not None:
            self.animator.play("fly", restart=True)
        self._set_animation_frame()
        return True

    def update(self, dt, player=None):
        if self.scared:
            step = min(dt, self.flee_time_remaining)
            self.set_position(
                self.position + self.flee_direction * self.flee_speed * step
            )
            self.flee_time_remaining -= step
            self._animate(step)
            if self.flee_time_remaining <= 0.0:
                self.kill()
            return

        if player is not None:
            player_center = (
                pygame.Vector2(player.position)
                + player.avatar_extent / 2
            )
            enemy_center = self.position + self.avatar_extent / 2
            to_player = player_center - enemy_center
            distance = to_player.length()

            if 0 < distance <= self.detection_radius:
                step = min(self.speed * dt, distance)
                displacement = to_player * (step / distance)
                if displacement.x != 0:
                    self.facing_direction = (
                        1 if displacement.x > 0 else -1
                    )
                self.set_position(self.position + displacement)

        # Homing geese continue flapping while waiting or pursuing.
        self._animate(dt)
