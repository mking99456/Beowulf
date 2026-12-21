# application.py

import pygame
import logging

logger = logging.getLogger(__name__)

from Config.config import SCREEN
from enum import Enum, auto

from game import Game, GameEvent
from Entities.player_factory import create_player

from Utilities.animation import (
    AnimationClip,
    AnimationController,
    load_horizontal_spritesheet,
)

import random
from Utilities.screen_art import load_intermission_image, fit_image_to_screen, draw_centered_image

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

        self.level_complete_image = None
        self.level_complete_caption = None

        menu_frames = load_horizontal_spritesheet(
            "Image/Screens/menuscreen.png",
            frame_width=1280,
            frame_height=720,
            frame_count=2,
        )

        self.menu_animator = AnimationController()

        self.menu_animator.add(
            "main_menu",
            AnimationClip(
                frames=menu_frames,
                fps=2.0,   # swap every 1 second
                loop=True,
            ),
        )

        self.menu_animator.play("main_menu")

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
                self._update_menu(dt, events)

            elif self.state is ApplicationState.PLAYING:
                self._update_playing(dt, events)

            elif self.state is ApplicationState.PAUSED:
                self._update_pause_menu(events)

            elif self.state is ApplicationState.LEVEL_COMPLETE:
                self._update_level_complete_screen(events)

            elif self.state is ApplicationState.GAME_COMPLETE:
                self._update_game_complete_screen(events)

    def _update_menu(self, dt, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key == pygame.K_RETURN:
                self.start_new_game()
                return

            if event.key == pygame.K_ESCAPE:
                self.set_state(
                    ApplicationState.EXITING
                )
                return

        self.menu_animator.update(dt)

        frame = self.menu_animator.get_frame()

        self.screen.blit(
            frame,
            (0, 0),
        )

        pygame.display.flip()

    def _update_playing(self, dt, events):
        result = self.game.update(dt, events)

        if result is GameEvent.PAUSE_REQUESTED:
            self.set_state(ApplicationState.PAUSED)
            return

        elif result is GameEvent.LEVEL_COMPLETE:
            self._prepare_level_complete_screen()
            self.set_state(ApplicationState.LEVEL_COMPLETE)
            return

        elif result is GameEvent.GAME_COMPLETE:
            self.set_state(ApplicationState.GAME_COMPLETE)
            return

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

    def _prepare_level_complete_screen(self):
        """
        Choose and prepare the transition art for the level that
        was just completed.

        This is called before advance_level(), so self.game.level
        still refers to the completed level.
        """
        level = self.game.level

        self.level_complete_image = None
        self.level_complete_caption = (
            level.transition_caption
        )

        if not level.transition_images:
            return

        filename = random.choice(
            level.transition_images
        )

        source_image = load_intermission_image(
            filename
        )

        self.level_complete_image = (
            fit_image_to_screen(
                source_image,
                self.screen.get_size(),
            )
        )

        logger.info(
            "Level completion image selected: %s",
            filename,
        )

    def _draw_level_complete_screen(self):
        self.screen.fill("black")

        # -------------------------------------------------
        # Dog photograph
        # -------------------------------------------------

        if self.level_complete_image is not None:
            draw_centered_image(
                self.screen,
                self.level_complete_image,
            )
        #else:
        #    self._draw_centered_screen(
        #        "Level Complete!",
        #        ("Press Enter to continue",),
        #    )

        # -------------------------------------------------
        # Text overlay
        # -------------------------------------------------

        title_font = pygame.font.Font(
            None,
            56,
        )

        body_font = pygame.font.Font(
            None,
            32,
        )

        # Put a translucent backing behind the bottom text
        # so it remains readable over bright photos.
        overlay_height = 120

        overlay = pygame.Surface(
            (
                self.screen.get_width(),
                overlay_height,
            ),
            pygame.SRCALPHA,
        )

        overlay.fill(
            (0, 0, 0, 150)
        )

        self.screen.blit(
            overlay,
            (
                0,
                self.screen.get_height()
                - overlay_height,
            ),
        )

        # Caption
        if self.level_complete_caption:
            caption_surface = body_font.render(
                self.level_complete_caption,
                True,
                "white",
            )

            caption_rect = caption_surface.get_rect(
                center=(
                    self.screen.get_width() // 2,
                    self.screen.get_height() - 75,
                )
            )

            self.screen.blit(
                caption_surface,
                caption_rect,
            )

        # Continue prompt
        prompt_surface = body_font.render(
            "Press Enter to continue",
            True,
            "white",
        )

        prompt_rect = prompt_surface.get_rect(
            center=(
                self.screen.get_width() // 2,
                self.screen.get_height() - 35,
            )
        )

        self.screen.blit(
            prompt_surface,
            prompt_rect,
        )

        pygame.display.flip()

    def _update_level_complete_screen(
        self,
        events,
    ):
        for event in events:
            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_RETURN
            ):
                self.game.advance_level()

                # Clear intermission data now that it is over.
                self.level_complete_image = None
                self.level_complete_caption = None

                self.set_state(
                    ApplicationState.PLAYING
                )

                return

        self._draw_level_complete_screen()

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