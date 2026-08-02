# game.py

from dataclasses import dataclass

import pygame

from Levels.level_loader import load_level
from input import gather_input
from update import update_player
from Config.config import DEFAULT_PHYSICS_PROFILE, SCREEN, WORLD
import Utilities.background as background


@dataclass
class GameTickResult:
    quit_requested: bool = False
    game_complete: bool = False


class Game:
    def __init__(
        self,
        screen,
        clock,
        player,
        starting_level_id,
    ):
        self.screen = screen
        self.clock = clock
        self.player = player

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

        self.physics_profile = (
            self.level.physics_overrides.resolve(
                DEFAULT_PHYSICS_PROFILE
            )
        )

        self._reset_level_state()
        self._apply_player_spawn()

    def _reset_level_state(self):
        self.carried_item = None
        self.delivered_items = 0

    def _apply_player_spawn(self):
        spawn = self.level.player_spawn

        self.player.set_position(spawn.position)
        self.player.set_velocity(spawn.velocity)

        # Useful once the player supports directional animation.
        self.player.facing_direction = spawn.facing_direction

    def restart_level(self):
        # build_level() returns fresh groups and fresh objects.
        self.load_level(self.current_level_id)

    def complete_level(self):
        completed_level_id = self.current_level_id
        next_level_id = self.level.next_level_id

        self.completed_levels.add(completed_level_id)

        if next_level_id is None:
            return False

        self.load_level(next_level_id)
        return True
    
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

        print(
            f"Delivered {delivered_item.name} to {safe_zone.name}. "
            f"Deliveries: {self.delivered_items}/"
            f"{self.level.required_deliveries}"
        )

        #if self.delivered_items >= self.level.required_deliveries:
    
    def _draw_carried_item(self):
        if self.carried_item is None:
            return

        rect = self.carried_item.image.get_rect(
            midbottom=(
                self.player.rect.centerx,
                self.player.rect.top - 5,
            )
        )

        self.screen.blit(
            self.carried_item.image,
            rect,
        )

    def render(self):
        self.screen.fill("black")
        
        #Update below to be level-dependent
        background.create_full_background(self.screen, is_day=True)

        self.level.platforms.draw(self.screen)
        self.level.safe_zones.draw(self.screen)
        self.level.collectibles.draw(self.screen)
        self.level.hazards.draw(self.screen)
        self.level.enemies.draw(self.screen)

        self.player.draw(self.screen)
        self._draw_carried_item()

        pygame.display.flip()

    def tick(self) -> GameTickResult:
        dt = self.clock.tick(SCREEN.fps) / 1000.0
        intent = gather_input()

        if intent.quit:
            return GameTickResult(
                quit_requested=True
            )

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

        if self._handle_hazards():
            self.restart_level()
            self.render()
            return GameTickResult()
        self._handle_collectibles()
        self._handle_safe_zones()

        game_complete = False

        if (
            self.delivered_items
            >= self.level.required_deliveries
        ):
            loaded_next_level = self.complete_level()

            if not loaded_next_level:
                game_complete = True

        self.render()

        return GameTickResult(
            game_complete=game_complete
        )