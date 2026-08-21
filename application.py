# application.py

import pygame
import logging

logger = logging.getLogger(__name__)

from Config.config import SCREEN
from enum import Enum, auto

from game import Game, GameEvent
from Entities.player_factory import create_player


class ApplicationState(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    LEVEL_COMPLETE = auto()
    GAME_COMPLETE = auto()
    EXITING = auto()


class Application:
    def __init__(self, screen, clock):
        self.screen = screen
        self.clock = clock

        self.state = ApplicationState.MENU
        self.game = None

    def set_state(self, new_state: ApplicationState):
        if new_state is self.state:
            return

        logger.info(
            "Application state: %s -> %s",
            self.state.name,
            new_state.name,
        )

        self.state = new_state

    def start_new_game(self):
        player = create_player()

        self.game = Game(
            screen=self.screen,
            player=player,
            starting_level_id="Level1",
        )

        self.set_state(ApplicationState.PLAYING)

    def run(self):
        while self.state is not ApplicationState.EXITING:
            dt = self.clock.tick(SCREEN.fps) / 1000.0
            events = pygame.event.get()

            if any(event.type == pygame.QUIT
                   for event in events):
                self.set_state(ApplicationState.EXITING)
                continue

            if self.state is ApplicationState.MENU:
                self._update_menu(events)

            elif self.state is ApplicationState.PLAYING:
                self._update_playing(dt, events)

            elif self.state is ApplicationState.PAUSED:
                self._update_pause_menu(events)

            elif self.state is ApplicationState.LEVEL_COMPLETE:
                self._update_level_complete_screen(events)

            elif self.state is ApplicationState.GAME_COMPLETE:
                self._update_game_complete_screen(events)

    def _update_menu(self, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_RETURN:
                self.start_new_game()
                return

            if event.key == pygame.K_ESCAPE:
                self.set_state(ApplicationState.EXITING)
                return

        self._draw_centered_screen(
            "The Adventures of Beowulf",
            (
                "Press Enter to start",
                "Press Escape to quit",
            ),
        )

    def _update_playing(self, dt, events):
        result = self.game.update(dt, events)

        if result is GameEvent.PAUSE_REQUESTED:
            self.set_state(ApplicationState.PAUSED)

        elif result is GameEvent.LEVEL_COMPLETE:
            self.set_state(ApplicationState.LEVEL_COMPLETE)

        elif result is GameEvent.GAME_COMPLETE:
            self.set_state(ApplicationState.GAME_COMPLETE)

        self.game.render()

    def _update_pause_menu(self, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_ESCAPE:
                self.set_state(ApplicationState.PLAYING)
                return

            if event.key == pygame.K_m:
                self.game = None
                self.set_state(ApplicationState.MENU)
                return

        self._draw_centered_screen(
            "Paused",
            (
                "Press Escape to resume",
                "Press M for the main menu",
            ),
        )

    def _update_level_complete_screen(self, events):
        for event in events:
            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_RETURN
            ):
                self.game.advance_level()
                self.set_state(ApplicationState.PLAYING)
                return

        self._draw_centered_screen(
            "Level Complete!",
            ("Press Enter to continue",),
        )

    def _update_game_complete_screen(self, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_RETURN:
                self.game = None
                self.set_state(ApplicationState.MENU)
                return

            if event.key == pygame.K_ESCAPE:
                self.set_state(ApplicationState.EXITING)
                return

        self._draw_centered_screen(
            "Adventure Complete!",
            (
                "Press Enter for the main menu",
                "Press Escape to quit",
            ),
        )

    def _draw_centered_screen(
        self,
        title,
        instructions,
    ):
        self.screen.fill("black")

        title_font = pygame.font.Font(None, 72)
        body_font = pygame.font.Font(None, 36)

        title_surface = title_font.render(
            title,
            True,
            "white",
        )

        title_rect = title_surface.get_rect(
            center=(
                self.screen.get_width() // 2,
                self.screen.get_height() // 3,
            )
        )

        self.screen.blit(title_surface, title_rect)

        for index, instruction in enumerate(instructions):
            surface = body_font.render(
                instruction,
                True,
                "white",
            )

            rect = surface.get_rect(
                center=(
                    self.screen.get_width() // 2,
                    self.screen.get_height() // 2
                    + index * 45,
                )
            )

            self.screen.blit(surface, rect)

        pygame.display.flip()