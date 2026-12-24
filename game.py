# game.py

from dataclasses import replace

import pygame
import logging

from Levels.level_loader import load_level
from input import gather_input
from update import update_player
from Config.config import DEFAULT_PHYSICS_PROFILE, WORLD
from Config.item_assets import load_equipment_image
from Config.dog_actions import BARK
import Utilities.background as background
from enum import Enum, auto
from Utilities.camera import Camera
from Entities.Dog import ActionState
from Utilities.level_label import draw_level_label
from Utilities.ui_font import ui_font

logger = logging.getLogger(__name__)

class GameEvent(Enum):
    NONE = auto()
    PAUSE_REQUESTED = auto()
    LEVEL_COMPLETE = auto()
    GAME_COMPLETE = auto()


class Game:
    def __init__(
        self,
        screen,
        player,
        starting_level_id,
    ):
        self.screen = screen
        self.player = player
        self.camera = Camera(self.screen.get_size())

        self.current_level_id = None
        self.level = None

        # Persistent playthrough state
        self.inventory = []
        self.completed_levels = set()

        # Per-level state
        self.carried_item = None
        self.delivered_items = 0

        self.player_equipment = []
        self._carried_item_left_image = None

        # Cache the faint overlay/text instead of allocating each frame.
        self._faint_overlay = pygame.Surface(
            self.screen.get_size(), pygame.SRCALPHA
        )
        self._faint_overlay.fill((0, 0, 0, 130))
        faint_font = ui_font(56, bold=True)
        self._faint_text = faint_font.render("Beowulf fainted!", True, "white")

        self.load_level(starting_level_id)
        

    def load_level(self, level_id):
        self.level = load_level(level_id)
        self.current_level_id = level_id
        self.level_title_time_remaining = 3.5

        self.background_renderer = (
            background.build_background(
                self.level.background_id,
                self.screen.get_size(),
                scroll_factor=self.level.background_scroll_factor,
                offset=self.level.background_offset,
            )
        )

        self.physics_profile = (
            self.level.physics_overrides.resolve(
                DEFAULT_PHYSICS_PROFILE
            )
        )

        self._reset_level_state()
        self._apply_player_spawn()
        self._load_player_equipment()

        self.camera.snap_to(self.player,self.level.world_size)

        logger.info("Loading level %s %s",self.level.level_id,self.level.display_name)

    def _reset_level_state(self):
        self.carried_item = None
        self._carried_item_left_image = None
        self.delivered_items = 0
        self.faint_time_remaining = 0.0
        self.player.is_carrying = False

    def _apply_player_spawn(self):
        spawn = self.level.player_spawn

        self.player.set_position(spawn.position)
        self.player.set_velocity(spawn.velocity)

        self.player.reset_visual_state(spawn.facing_direction)

    def restart_level(self):
        # build_level() returns fresh groups and fresh objects.
        logger.info("Restarting level %s %s",self.level.level_id,self.level.display_name)
        self.load_level(self.current_level_id)
    
    def advance_level(self):
        completed_level_id = self.current_level_id
        next_level_id = self.level.next_level_id

        self.completed_levels.add(completed_level_id)

        if next_level_id is None:
            raise RuntimeError(
                "Cannot advance: current level has no next level."
            )

        logger.info("Completing level %s %s",self.level.level_id,self.level.display_name)
        self.load_level(next_level_id)
    
    def _handle_hazards(self):
        return self._collided_sprite(
            self.player,
            self.level.hazards,
        )
    
    @staticmethod
    def _collided_sprite(player, group):
        return pygame.sprite.spritecollideany(
            player,
            group,
            collided=pygame.sprite.collide_mask,
        )
    
    def _collided_dangerous_actor(self):
        """
        Check both enemies and creatures for dangerous contact.
        """
        for group in (
            self.level.enemies,
            self.level.creatures,
        ):
            hits = pygame.sprite.spritecollide(
                self.player,
                group,
                dokill=False,
                collided=pygame.sprite.collide_mask,
            )

            dangerous_by_default = (
                group is self.level.enemies
            )

            for actor in hits:
                if getattr(
                    actor,
                    "is_dangerous",
                    dangerous_by_default,
                ):
                    return actor

        return None

    def _handle_collectibles(self):
        """
        Pick up one item when the player is not already carrying something.
        """
        if self.carried_item is not None:
            return

        item = self._collided_sprite(
            self.player,
            self.level.collectibles,
        )

        if item is None:
            return
        
        # Harmless bluebirds, American goose guardians, and optionally
        # American patrollers / homing geese can guard specific items.
        for group in (self.level.creatures, self.level.enemies):
            for actor in group:
                guarding = getattr(actor, "is_guarding", None)
                if callable(guarding) and guarding(item):
                    return

        self.carried_item = item
        self._carried_item_left_image = pygame.transform.flip(
            item.image, True, False
        )
        self.player.is_carrying = True

        # Remove the item from the visible/collidable level group while
        # preserving the object itself in self.carried_item.
        self.level.collectibles.remove(item)

        logger.info("Collected: %s", item.name)

    def _handle_safe_zones(self):
        """
        Deliver the currently carried item when touching a safe zone.
        """
        if self.carried_item is None:
            return

        safe_zone = self._collided_sprite(
            self.player,
            self.level.safe_zones,
        )

        if safe_zone is None:
            return

        delivered_item = self.carried_item
        self.carried_item = None
        self._carried_item_left_image = None
        self.player.is_carrying = False
        self.delivered_items += 1

        logger.info(
            f"Delivered {delivered_item.name} to {safe_zone.name}. "
            f"Deliveries: {self.delivered_items}/"
            f"{self.level.required_deliveries}"
        )

        #if self.delivered_items >= self.level.required_deliveries:

    def _handle_bark(self):
        bark_origin = pygame.Vector2(
            self.player.rect.center
        )

        bark_radius_sq = BARK.radius_px ** 2

        logger.info("Beowulf barked")

        for creature in self.level.creatures:
            displacement = (
                pygame.Vector2(creature.rect.center)
                - bark_origin
            )

            if displacement.length_squared() <= bark_radius_sq:
                creature.react_to_bark(
                    bark_origin
                )

                logger.info(
                    "Bark affected creature: %s",
                    creature.name,
                )

        for enemy in self.level.enemies:

            # Not every enemy needs to respond to barking.
            reaction = getattr(enemy,"react_to_bark",None)
            if reaction is None:
                continue
            displacement = (pygame.Vector2(enemy.rect.center) - bark_origin)
            if (displacement.length_squared() <= bark_radius_sq):
                if reaction(bark_origin):
                    logger.info("Bark frightened enemy: %s",enemy.name)
    
    def _draw_carried_item(self, player_screen_rect):
        """
        Draw the carried object attached to Beowulf's mouth.

        The mouth attachment point changes with the active
        animation and frame, so carried objects follow
        the dog's head as he walks, jumps, or barks.
        """

        if self.carried_item is None:
            return

        # --------------------------------------------------
        # 1. Get the current mouth attachment point
        # --------------------------------------------------

        mouth_local = self.player.get_attachment_point(
            "mouth"
        )

        if mouth_local is None:
            logger.warning(
                "Animation %s has no mouth attachment point",
                self.player.animator.current_name,
            )
            return

        # --------------------------------------------------
        # 2. Convert sprite-local coordinates to screen
        # --------------------------------------------------

        mouth_screen = pygame.Vector2(
            player_screen_rect.left + mouth_local.x,
            player_screen_rect.top + mouth_local.y,
        )

        # --------------------------------------------------
        # 3. Prepare the carried object's image
        # --------------------------------------------------

        item_image = self.carried_item.image

        # A small amount of overlap makes the item appear
        # held in the mouth instead of floating in front.
        grip_overlap = 5

        # --------------------------------------------------
        # 4. Position the item according to facing direction
        # --------------------------------------------------

        if self.player.facing_direction >= 0:

            # Dog faces right.
            # Item extends to the right of the mouth.
            item_rect = item_image.get_rect(
                midleft=(
                    round(mouth_screen.x - grip_overlap),
                    round(mouth_screen.y),
                )
            )

        else:

            # Dog faces left.
            # Flip the item so it faces with Beowulf.
            # The flipped art is prepared once on collection.
            item_image = self._carried_item_left_image

            # Item extends to the left of the mouth.
            item_rect = item_image.get_rect(
                midright=(
                    round(mouth_screen.x + grip_overlap),
                    round(mouth_screen.y),
                )
            )

        # --------------------------------------------------
        # 5. Draw
        # --------------------------------------------------

        self.screen.blit(
            item_image,
            item_rect,
        )

    def _draw_group(self, group):
        viewport = self.screen.get_rect()
        for sprite in group:
            screen_rect = self.camera.apply_rect(sprite.rect)
            if not viewport.colliderect(screen_rect):
                continue  # Skip sprites wholly outside the camera viewport.
            # Draw the main sprite.
            self.screen.blit(sprite.image,screen_rect)

            # Draw optional equipment or other
            # visual overlays, if supported.
            draw_overlay = getattr(sprite,"draw_overlay",None)

            if callable(draw_overlay):
                draw_overlay(self.screen,screen_rect)

    def _load_player_equipment(self):
        #Build the visual equipment list for the current level.

        self.player_equipment = []

        for equipment_id in self.level.player_equipment:
            image, spec = load_equipment_image(equipment_id)
            flipped = (
                pygame.transform.flip(image, True, False)
                if spec.flip_with_player else image
            )
            self.player_equipment.append(
                (equipment_id, image, flipped, spec)
            )

    def _draw_player_equipment(
        self,
        player_screen_rect,
    ):
        for (
            equipment_id,
            source_image,
            flipped_image,
            spec,
        ) in self.player_equipment:

            # Current anatomical attachment point within the
            # player's animation frame.
            player_anchor_local = (
                self.player.get_attachment_point(
                    spec.player_attachment
                )
            )

            if player_anchor_local is None:
                logger.warning(
                    "Player animation %s has no attachment "
                    "point %s for equipment %s",
                    self.player.animator.current_name,
                    spec.player_attachment,
                    equipment_id,
                )
                continue

            # Convert from sprite-local coordinates to screen coordinates.
            player_anchor_screen = pygame.Vector2(
                player_screen_rect.left
                + player_anchor_local.x,
                player_screen_rect.top
                + player_anchor_local.y,
            )

            image = source_image

            mount_x, mount_y = spec.mount_point

            # Mirror both the artwork and its mount location.
            if (
                self.player.facing_direction < 0
                and spec.flip_with_player
            ):
                image = flipped_image

                mount_x = (
                    image.get_width()
                    - 1
                    - mount_x
                )

            equipment_rect = image.get_rect()

            # Align the helmet's mount point exactly to the
            # dog's current head attachment point.
            equipment_rect.topleft = (
                round(
                    player_anchor_screen.x
                    - mount_x
                ),
                round(
                    player_anchor_screen.y
                    - mount_y
                ),
            )

            self.screen.blit(
                image,
                equipment_rect,
            )

    def render(self):
        self.background_renderer.draw(self.screen, self.camera.offset.x)
        self._draw_group(self.level.platforms)
        self._draw_group(self.level.decorations)
        self._draw_group(self.level.safe_zones)
        self._draw_group(self.level.collectibles)
        self._draw_group(self.level.hazards)
        self._draw_group(self.level.enemies)
        self._draw_group(self.level.creatures)

        if self.level.boss_encounter is not None:
            self.level.boss_encounter.draw_warning(self.screen, self.camera)

        player_screen_rect = self.camera.apply_rect(self.player.rect)

        self.screen.blit(self.player.image,player_screen_rect,)
        self._draw_player_equipment(player_screen_rect)

        self._draw_carried_item(player_screen_rect)

        if self.player.action_state is ActionState.BARKING:
            center_world = pygame.Vector2(self.player.rect.center)
            center_screen = self.camera.world_to_screen(center_world)

            pygame.draw.circle(
                self.screen,
                "lightblue",
                (
                    round(center_screen.x),
                    round(center_screen.y),
                ),
                round(BARK.radius_px),
                width=2,
            )
        
        if self.level.boss_encounter is not None:
            self.level.boss_encounter.draw_hud(self.screen)

        if self.level_title_time_remaining > 0.0:
            draw_level_label(
                self.screen, self.level.level_id, self.level.display_name
            )

        if self.faint_time_remaining > 0.0:
            self.screen.blit(self._faint_overlay, (0, 0))
            text_rect = self._faint_text.get_rect(
                center=self.screen.get_rect().center
            )
            self.screen.blit(self._faint_text, text_rect)

        pygame.display.flip()

    def update(self, dt, events) -> GameEvent:
        self.background_renderer.update(dt)
        self.level_title_time_remaining = max(
            0.0, self.level_title_time_remaining - max(0.0, dt)
        )

        # ------------------------------------------
        # Player fainting
        # ------------------------------------------

        if self.faint_time_remaining > 0.0:

            self.faint_time_remaining -= dt

            if self.faint_time_remaining <= 0.0:
                self.restart_level()

            return GameEvent.NONE

        intent = gather_input(events)

        if intent.pause_requested:
            return GameEvent.PAUSE_REQUESTED
        
        # --------------------------------------------------
        # Player actions
        # --------------------------------------------------

        bark_started = False

        if intent.bark_pressed:
            bark_started = self.player.try_start_action(
                ActionState.BARKING
            )

        # --------------------------------------------------
        # Movement restrictions
        # --------------------------------------------------

        physics_intent = intent

        if self.player.movement_locked:
            # Disable player-controlled movement and jumping.
            physics_intent = replace(
                intent,
                move_dir=pygame.Vector2(0, 0),
                jump_pressed=False,
            )

            # Gravity and collision resolution continue as normal.

        update_player(
            player=self.player,
            intent=physics_intent,
            dt=dt,
            ground_y=(
                self.screen.get_height()
                - WORLD.ground_height
            ),
            world_width=self.level.world_size.x,
            platforms=self.level.platforms,
            physics_profile=self.physics_profile,
        )

        self.player.update_state_from_motion(physics_intent)
        if bark_started:
            self._handle_bark()
        self.player.update_action(dt)
        self.player.update_animation(dt)

        # Non-hostile creatures update independently
        self.level.creatures.update(dt)
        self.level.decorations.update(dt)

        # Level-specific pursuers spawn after player motion, but before
        # enemy updates, so they use ordinary homing/bark/collision rules.
        if self.level.chase_encounter is not None:
            self.level.chase_encounter.update(dt, self.player, self.level)

        # Enemies update independently
        # All enemies receive the current player as a target
        self.level.enemies.update(dt,self.player)

        if self.level.boss_encounter is not None:
            self.level.boss_encounter.update(dt, self.player, self.level)
            if self.level.boss_encounter.defeated:
                self.camera.follow(self.player, self.level.world_size)
                return GameEvent.GAME_COMPLETE

        # All hazards and dangerous actors use the same fainting sequence.
        hazard = self._handle_hazards()
        dangerous_actor = self._collided_dangerous_actor()

        collision_source = (
            hazard if hazard is not None
            else dangerous_actor
        )

        if collision_source is not None:
            logger.info(
                "Beowulf fainted after touching %s",
                collision_source.name,
            )

            self.faint_time_remaining = 0.8

            self.camera.follow(
                self.player,
                self.level.world_size,
            )

            return GameEvent.NONE

        # --------------------------------------------------
        # Collectibles and deliveries
        # --------------------------------------------------

        self._handle_collectibles()
        self._handle_safe_zones()

        # --------------------------------------------------
        # Level completion
        # --------------------------------------------------

        if (self.level.boss_encounter is None
                and self.delivered_items >= self.level.required_deliveries):
            if self.level.next_level_id is None:
                return GameEvent.GAME_COMPLETE

            return GameEvent.LEVEL_COMPLETE

        # --------------------------------------------------
        # Camera update
        # --------------------------------------------------

        self.camera.follow(
            self.player,
            self.level.world_size,
        )

        return GameEvent.NONE