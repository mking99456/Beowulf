import pygame
from enum import Enum, auto
from Entities.Avatar import Avatar
from Utilities.animation import AnimationController
from Config.dog_actions import BARK

class LocomotionState(Enum):
    IDLE = auto()
    WALKING = auto()
    RUNNING = auto()
    JUMPING = auto()
    FALLING = auto()

class ActionState(Enum):
    NONE = auto()
    BARKING = auto()
    BITING = auto()
    BATTING = auto()

ACTION_DEFINITIONS = {
    ActionState.BARKING: BARK,
}

class Dog(Avatar):
    MOTION_EPS = 1.0 #pixels / second

    def __init__(
        self,
        name,
        position,
        geometry,
        animations,
        velocity = None
    ):
        super().__init__(
            name=name,
            position=position,
            velocity=velocity,
            geometry=geometry,
            kind="player",
        )

        self.locomotion_state = LocomotionState.IDLE
        self.action_state = ActionState.NONE
        self.action_time_remaining = 0.0
        self.action_cooldown_remaining = 0.0
        self.is_carrying = False

        self.facing_direction = 1

        self.animator = AnimationController()

        for name, clip in animations.items():
            self.animator.add(name, clip)

        self.update_animation(0.0)

    def update_state_from_motion(self,intent):
        # Facing should respond to what the player is trying to do,
        # rather than waiting for inertia to reverse velocity.
        if intent.move_dir.x > 0:
            self.facing_direction = 1

        elif intent.move_dir.x < 0:
            self.facing_direction = -1

        velocity = self.get_velocity()

        if velocity.y < -self.MOTION_EPS:
            self.locomotion_state = LocomotionState.JUMPING

        elif velocity.y > self.MOTION_EPS:
            self.locomotion_state = LocomotionState.FALLING

        elif abs(velocity.x) > self.MOTION_EPS:
            self.locomotion_state = LocomotionState.WALKING

        else:
            self.locomotion_state = LocomotionState.IDLE

    def try_start_action(self, action: ActionState) -> bool:
        """
        Attempt to start an action.

        Returns True only when the action actually starts.
        """

        if self.action_state is not ActionState.NONE:
            return False

        if self.action_cooldown_remaining > 0.0:
            return False

        if action not in ACTION_DEFINITIONS:
            return False

        definition = ACTION_DEFINITIONS[action]

        self.action_state = action
        self.action_time_remaining = definition.duration

        return True


    def update_action(self, dt):
        """
        Advance the active action timer.

        The action state automatically returns to NONE after its duration.
        Cooldown begins when the action finishes.
        """

        if self.action_state is not ActionState.NONE:
            self.action_time_remaining = max(
                0.0,
                self.action_time_remaining - dt,
            )

            if self.action_time_remaining <= 0.0:
                finished_action = self.action_state
                definition = ACTION_DEFINITIONS[finished_action]

                self.action_state = ActionState.NONE
                self.action_cooldown_remaining = definition.cooldown

        else:
            self.action_cooldown_remaining = max(
                0.0,
                self.action_cooldown_remaining - dt,
            )


    @property
    def movement_locked(self) -> bool:
        if self.action_state is ActionState.NONE:
            return False

        definition = ACTION_DEFINITIONS[self.action_state]
        return definition.locks_movement

    def choose_animation(self):
        # Action animations take priority.
        if self.action_state is ActionState.BARKING:
            return "bark"

        if self.action_state is ActionState.BITING:
            return "bite"

        if self.action_state is ActionState.BATTING:
            return "bat"

        # Otherwise use locomotion.
        if self.locomotion_state is LocomotionState.JUMPING:
            return "jump"

        if self.locomotion_state is LocomotionState.FALLING:
            return "jump" #for now
            #return "fall"

        if self.locomotion_state is LocomotionState.WALKING:
            if (self.is_carrying and self.animator.has_clip("walk_carry")):
                return "walk_carry"
            return "walk"

        if self.locomotion_state is LocomotionState.RUNNING:
            return "run"

        # Idle pose: first walking frame.
        if (self.is_carrying and self.animator.has_clip("walk_carry")):
            return "walk_carry"
        return "walk" #current default
    
    def update_animation(self, dt):
        animation_name = self.choose_animation()

        if animation_name is None:
            return
        
        # Save the animation's current frame before switching.
        previous_name = self.animator.current_name
        previous_frame = self.animator.frame_index
        previous_timer = self.animator.frame_timer

        self.animator.play(animation_name)

        # Preserve stride phase when switching between
        # normal walk and open-mouth walk.
        if (
            {previous_name, animation_name}
            == {"walk", "walk_carry"}
        ):
            self.animator.frame_index = min(
                previous_frame,
                len(self.animator.current_clip.frames) - 1,
            )

            self.animator.frame_timer = previous_timer
        
        if (animation_name in ("walk","walk_carry")
            and (self.locomotion_state is LocomotionState.IDLE
                or self.action_state is ActionState.BARKING
            )
        ):
            self.animator.frame_index = 0
            self.animator.frame_timer = 0.0

        else:
            self.animator.update(dt)

        source_frame = self.animator.get_frame()

        if source_frame is None:
            return
        
        # Sprite artwork faces right by default.
        if self.facing_direction < 0:
            frame = pygame.transform.flip(
                source_frame,
                True,
                False,
            )
        else:
            frame = source_frame

        self.image = frame

        # Gameplay trigger collisions now follow the actual visible
        # non-transparent sprite boundary.
        self.mask = pygame.mask.from_surface(self.image)

        # Re-anchor the 64x64 visual sprite to the fixed physics body.
        self.sync_sprite()

    def sync_sprite(self):
        """
        Anchor the visual sprite at the bottom-center of the fixed
        physics body.

        self.position and avatar_extent remain the physics representation.
        self.rect is the 64x64 visual/collision-mask rectangle.
        """

        if not hasattr(self, "image"):
            return

        physics_center_x = (
            self.position.x
            + self.avatar_extent.x / 2
        )

        physics_bottom_y = (
            self.position.y
            + self.avatar_extent.y
        )

        self.rect = self.image.get_rect(
            midbottom=(
                round(physics_center_x),
                round(physics_bottom_y),
            )
        )

    def reset_visual_state(self, facing_direction=1):
        self.is_carrying = False
        self.facing_direction = facing_direction
        self.locomotion_state = LocomotionState.IDLE
        self.action_state = ActionState.NONE
        self.action_time_remaining = 0.0
        self.action_cooldown_remaining = 0.0

        self.animator.current_name = None
        self.update_animation(0.0)

    def get_attachment_point(self, name):
        """
        Return an attachment point relative to the current displayed
        sprite's top-left corner.

        Attachment coordinates are authored for the source artwork
        facing right, so mirror x when facing left.
        """

        point = self.animator.get_attachment_point(name)

        if point is None:
            return None

        point = pygame.Vector2(point)

        if self.facing_direction < 0:
            point.x = (
                self.image.get_width()
                - 1
                - point.x
            )

        return point
