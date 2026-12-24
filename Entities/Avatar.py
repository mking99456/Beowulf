# Utilities/Avatar.py

import pygame
from Config.config import PLAYER
from Utilities.animation import AnimationClip, AnimationController


class Geometry:
    """
    Describes how an in-game object is rendered and how large its collision
    surface is.

    image should be a pygame.Surface if provided.
    """

    def __init__(
        self,
        shape_type="circle",
        width=PLAYER.width,
        height=PLAYER.height,
        image=None,
        color="red",
    ):
        self.shape_type = shape_type
        self.width = width
        self.height = height
        self.image = image
        self.color = color


class InGameObject(pygame.sprite.Sprite):
    """
    Base class for any visible, collidable object in the game.

    Appropriate for:
        - collectibles
        - goals and safe zones
        - hazards
        - platforms
        - decorations
        - other stationary sprites

    Position refers to the top-left corner of the object.
    """

    def __init__(
        self,
        name,
        position,
        geometry=None,
        kind="object",
        restitution=None,
    ):
        super().__init__()

        self.name = name
        self.kind = kind
        self.restitution = restitution
        self.position = pygame.Vector2(position)

        self.geometry = Geometry() if geometry is None else geometry
        self.avatar_extent = pygame.Vector2(
            self.geometry.width,
            self.geometry.height,
        )

        # pygame.sprite collision and rendering attributes
        self.image = self._build_image()
        self.rect = self.image.get_rect(
            topleft=(
                round(self.position.x),
                round(self.position.y),
            )
        )
        self.mask = pygame.mask.from_surface(self.image)

    def _build_image(self) -> pygame.Surface:
        """
        Construct the sprite surface from either a supplied image or a
        simple geometric shape.
        """
        width = int(self.geometry.width)
        height = int(self.geometry.height)

        if width <= 0 or height <= 0:
            raise ValueError(
                f"Object dimensions must be positive; received "
                f"{width} by {height}."
            )

        if self.geometry.image is not None:
            if not isinstance(self.geometry.image, pygame.Surface):
                raise TypeError(
                    "Geometry.image must be a pygame.Surface or None."
                )

            # These are pixel-art assets: avoid smoothing sharp edges.
            # Many factory images already have the requested dimensions.
            if self.geometry.image.get_size() == (width, height):
                return self.geometry.image.copy()
            return pygame.transform.scale(
                self.geometry.image,
                (width, height),
            )

        surface = pygame.Surface(
            (width, height),
            flags=pygame.SRCALPHA,
        )

        if self.geometry.shape_type == "circle":
            radius = min(width, height) // 2
            center = (width // 2, height // 2)

            pygame.draw.circle(
                surface,
                self.geometry.color,
                center,
                radius,
            )

        elif self.geometry.shape_type in ("rect", "rectangle"):
            pygame.draw.rect(
                surface,
                self.geometry.color,
                pygame.Rect(0, 0, width, height),
            )

        else:
            raise ValueError(
                f"Unsupported shape type: "
                f"{self.geometry.shape_type!r}"
            )

        return surface

    def sync_sprite(self):
        """
        Keep pygame's integer Rect synchronized with the floating-point
        physics position.

        The mask does not need to be rebuilt when only position changes.
        """
        self.rect.topleft = (
            round(self.position.x),
            round(self.position.y),
        )

    def rebuild_sprite(self):
        """
        Rebuild image, rect, and mask after changing geometry or image.

        Preserve the object's current world position.
        """
        self.avatar_extent.update(
            self.geometry.width,
            self.geometry.height,
        )

        self.image = self._build_image()
        self.rect = self.image.get_rect()
        self.sync_sprite()
        self.mask = pygame.mask.from_surface(self.image)

    # Getters and setters

    def get_name(self):
        return self.name

    def set_name(self, name):
        self.name = name
        return self.name

    def get_position(self):
        return self.position

    def set_position(self, position):
        self.position = pygame.Vector2(position)
        self.sync_sprite()
        return self.position

    def align_visual_bottom(self, surface_y):
        """Place the current sprite canvas on a horizontal world surface.

        Animated sprites can be much larger than their logical geometry.
        This aligns the *rendered rect*, rather than guessing an offset
        from the original collision body's height. Call this after the
        initial animation frame is selected.
        """
        dy = float(surface_y) - self.rect.bottom
        if dy:
            self.set_position((self.position.x, self.position.y + dy))
        return self

    def get_bottom(self):
        return self.position.y + self.avatar_extent.y

    def get_right(self):
        return self.position.x + self.avatar_extent.x

    def draw(self, screen):
        screen.blit(self.image, self.rect)


class Avatar(InGameObject):
    """
    A movable in-game character with velocity.

    Appropriate for:
        - the player
        - moving enemies
        - NPCs
        - other characters governed by the movement system
    """

    def __init__(
        self,
        name,
        position,
        velocity=None,
        geometry=None,
        kind="player",
    ):
        super().__init__(
            name=name,
            position=position,
            geometry=geometry,
            kind=kind,
        )

        self.velocity = (
            pygame.Vector2(0, 0)
            if velocity is None
            else pygame.Vector2(velocity)
        )

    def get_velocity(self):
        return self.velocity

    def set_velocity(self, velocity):
        self.velocity = pygame.Vector2(velocity)
        return self.velocity

    def move(self, delta):
        self.position += pygame.Vector2(delta)
        self.sync_sprite()
        return self.position

class AnimatedObject(InGameObject):
    """Simple animated prop or collectible.

    Frames are assumed to already have the desired display size. The sprite
    cycles through them in-place, preserving its current world position.
    """

    def __init__(
        self,
        name,
        position,
        frames,
        *,
        fps=6.0,
        loop=True,
        kind="object",
        restitution=None,
    ):
        if not frames:
            raise ValueError("AnimatedObject requires at least one frame")

        first_size = frames[0].get_size()
        for frame in frames[1:]:
            if frame.get_size() != first_size:
                raise ValueError(
                    "All AnimatedObject frames must have the same size; "
                    f"got {first_size} and {frame.get_size()}."
                )

        self.animator = AnimationController()
        self.animator.add(
            "idle",
            AnimationClip(
                frames=[frame.copy() for frame in frames],
                fps=fps,
                loop=loop,
            ),
        )
        self.animator.play("idle")

        super().__init__(
            name=name,
            position=position,
            geometry=Geometry(
                shape_type="rectangle",
                width=first_size[0],
                height=first_size[1],
                image=frames[0].copy(),
            ),
            kind=kind,
            restitution=restitution,
        )

    def update(self, dt, *args, **kwargs):
        previous_index = self.animator.frame_index
        self.animator.update(dt)

        if self.animator.frame_index == previous_index:
            return

        frame = self.animator.get_frame()
        if frame is None:
            return

        self.image = frame.copy()
        self.mask = pygame.mask.from_surface(self.image)
        self.rect.size = self.image.get_size()
        self.sync_sprite()
