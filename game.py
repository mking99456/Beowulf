# game.py
#Class Game covers game-state interactions

import pygame
import Utilities.background as background
from Utilities.player_coordinates import display_player_coordinates
from input import gather_input
from update import update_player
from Config.config import SCREEN, WORLD
from enum import Enum, auto
from Levels.level_loader import load_level


class GameStatus(Enum):
    RUNNING = auto()
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    PLAYER_FAINT = auto()
    LEVEL_COMPLETE = auto()
    GAME_COMPLETE = auto()

class Game:
    def __init__(self, screen, clock, player, starting_level_id):
        self.screen = screen
        self.clock = clock
        self.player = player
        self.current_level_id = starting_level_id
        self.level = None

        self.running = True
        self.status = GameStatus.RUNNING

        self.load_level(starting_level_id)

    def load_level(self, level_id):
        self.level = load_level(level_id)
        self.current_level_id = level_id

        self.player.set_position(
            self.level.player_start
        )
        self.player.set_velocity(
            self.level.player_initial_velocity
        )

        self.carried_item = None
        self.delivered_items = 0
        self.status = GameStatus.PLAYING

    def restart_level(self):
        self.load_level(self.current_level_id)

    def load_next_level(self):
        next_level_id = self.level.next_level_id

        if next_level_id is None:
            self.status = GameStatus.GAME_COMPLETE
            return

        self.load_level(next_level_id)

    def _reset_player(self):
        self.player.set_position(self.level.player_start)
        self.player.set_velocity(self.level.player_initial_velocity)

    def _draw_level(self):
        draw_order = (
            self.level.platforms,
            self.level.safe_zones,
            self.level.goals,
            self.level.collectibles,
            self.level.hazards,
            self.level.enemies,
        )

        for group in draw_order:
            group.draw(self.screen)

    def render(self):
        #background.create_full_background(self.screen, is_day=False, image_path=os.path.join('Image/Background', 'Bonnie.png'))
        background.create_full_background(self.screen, is_day=True)

        self._draw_level()
        self.player.draw(self.screen)
        self._draw_carried_item()

        if SCREEN.show_player_coordinates:
            display_player_coordinates(self.screen, self.player)

        pygame.display.flip()

    def _draw_carried_item(self):
        """
        Render the carried item just above the player.

        The item has been removed from its level group, but its image and rect
        still exist.
        """
        if self.carried_item is None:
            return

        carried_rect = self.carried_item.image.get_rect(
            midbottom=(
                self.player.rect.centerx,
                self.player.rect.top - 5,
            )
        )

        self.screen.blit(
            self.carried_item.image,
            carried_rect,
        )

    @staticmethod
    def _collided_sprite(player, group):
        """
        Return one colliding sprite from group, or None.

        collide_mask uses the image masks created by InGameObject.
        """
        return pygame.sprite.spritecollideany(
            player,
            group,
            collided=pygame.sprite.collide_mask,
        )
    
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
            self.status = GameStatus.PLAYER_FAINT
            return True

        return False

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

        if self.delivered_items >= self.level.required_deliveries:
            self.status = GameStatus.LEVEL_COMPLETE

    def _handle_state_transitions(self):
        if self.status is GameStatus.PLAYER_FAINT:
            self.restart_level()

        elif self.status is GameStatus.LEVEL_COMPLETE:
            self.load_next_level()

        elif self.status is GameStatus.GAME_COMPLETE:
            self.running = False

    def _handle_gameplay_interactions(self):
        """
        Process interactions after player movement is complete.

        Hazards are checked first so the player cannot collect or deliver
        an item on the same frame that they die.
        """
        if self._handle_hazards():
            return

        self._handle_collectibles()
        self._handle_safe_zones()

    def tick(self):
        dt = self.clock.tick(SCREEN.fps) / 1000.0
        intent = gather_input()
        if intent.quit:
            self.running = False
            return 0

        update_player(
            self.player,
            intent,
            dt,
            self.screen.get_height(),
            WORLD.ground_height,
            platforms = self.level.platforms
        )

        self._handle_gameplay_interactions()
        self.render()

    def run(self):
        while self.running:
            self.tick()
            self._handle_state_transitions()

