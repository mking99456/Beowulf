# game.py

from dataclasses import dataclass

import pygame
import logging

from Levels.level_loader import load_level
from input import gather_input
from update import update_player
from Config.config import DEFAULT_PHYSICS_PROFILE, SCREEN, WORLD
import Utilities.background as background
from enum import Enum, auto
from Utilities.camera import Camera
from Entities.Dog import LocomotionState, ActionState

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

        self.load_level(starting_level_id)

    def load_level(self, level_id):
        self.level = load_level(level_id)
        self.current_level_id = level_id

        self.background_surface = (
            background.build_background(
                self.level.background_id,
                self.screen.get_size(),
            )
        )

        self.physics_profile = (
            self.level.physics_overrides.resolve(
                DEFAULT_PHYSICS_PROFILE
            )
        )

        self._reset_level_state()
        self._apply_player_spawn()

        self.camera.snap_to(self.player,self.level.world_size)

        logger.info("Loading level %s %s",self.level.level_id,self.level.display_name)

    def _reset_level_state(self):
        self.carried_item = None
        self.delivered_items = 0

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
        hazard = self._collided_sprite(
            self.player,
            self.level.hazards,
        )

        enemy = self._collided_sprite(
            self.player,
            self.level.enemies,
        )

        if hazard is not None or enemy is not None:
            return True

        return False
    
    @staticmethod
    def _collided_sprite(player, group):
        return pygame.sprite.spritecollideany(
            player,
            group,
            collided=pygame.sprite.collide_mask,
        )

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

        self.carried_item = item

        # Remove the item from the visible/collidable level group while
        # preserving the object itself in self.carried_item.
        self.level.collectibles.remove(item)

        print(f"Collected: {item.name}")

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
        self.delivered_items += 1

        logger.info(
            f"Delivered {delivered_item.name} to {safe_zone.name}. "
            f"Deliveries: {self.delivered_items}/"
            f"{self.level.required_deliveries}"
        )

        #if self.delivered_items >= self.level.required_deliveries:
    
    def _draw_carried_item(
        self,
        player_screen_rect,
    ):
        if self.carried_item is None:
            return

        rect = self.carried_item.image.get_rect(
            midbottom=(
                player_screen_rect.centerx,
                player_screen_rect.top - 5,
            )
        )

        self.screen.blit(
            self.carried_item.image,
            rect,
        )

    def _draw_group(self, group):
        for sprite in group:
            screen_rect = self.camera.apply_rect(
                sprite.rect
            )

            self.screen.blit(
                sprite.image,
                screen_rect,
            )

    def render(self):
        #Update below to be level-dependent
        self.screen.blit(self.background_surface,(0, 0),)

        self._draw_group(self.level.platforms)
        self._draw_group(self.level.safe_zones)
        self._draw_group(self.level.collectibles)
        self._draw_group(self.level.hazards)
        self._draw_group(self.level.enemies)

        player_screen_rect = self.camera.apply_rect(self.player.rect)

        self.screen.blit(self.player.image,player_screen_rect,)

        self._draw_carried_item(player_screen_rect)

        pygame.display.flip()

    def update(self, dt, events) -> GameEvent:
        #dt = self.clock.tick(SCREEN.fps) / 1000.0
        intent = gather_input(events)

        if intent.pause_requested:
            return GameEvent.PAUSE_REQUESTED

        update_player(
            player=self.player,
            intent=intent,
            dt=dt,
            ground_y=(
                self.screen.get_height()
                - WORLD.ground_height
            ),
            world_width=self.level.world_size.x,
            platforms=self.level.platforms,
            physics_profile=self.physics_profile,
        )

        self.player.update_state_from_motion(intent)
        self.player.update_animation(dt)

        if self._handle_hazards():
            self.restart_level()
            self.camera.snap_to(self.player, self.level.world_size)
            return GameEvent.NONE
        
        self._handle_collectibles()
        self._handle_safe_zones()

        if (self.delivered_items >= self.level.required_deliveries):
            logger.info("Completed level %s",self.current_level_id)
            if self.level.next_level_id is None:
                return GameEvent.GAME_COMPLETE
            
            return GameEvent.LEVEL_COMPLETE

        self.camera.follow(self.player, self.level.world_size)

        return GameEvent.NONE