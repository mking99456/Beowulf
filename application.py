# application.py

import pygame
import logging

logger = logging.getLogger(__name__)

from Config.config import SCREEN
from enum import Enum, auto

from game import Game, GameEvent
from Entities.player_factory import create_player
from Utilities.cutscene import CutscenePlayer
from Utilities.save_progress import SavedProgress, load_progress, save_progress, save_file_path
from Utilities.options_screen import draw_options_screen

from Utilities.animation import (
    AnimationClip,
    AnimationController,
    load_horizontal_spritesheet,
)

import random
from Utilities.screen_art import load_intermission_image, fit_image_to_screen, draw_centered_image

class ApplicationState(Enum):
    MENU = auto()
    OPTIONS = auto()
    OPENING_CUTSCENE = auto()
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
        self.saved_progress = load_progress()
        self.pending_game = None
        self.cutscene = None
        self.options_return_state = ApplicationState.MENU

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

    def open_options(self, return_state: ApplicationState):
        """Remember whether Options was opened from MENU or PAUSED."""
        self.saved_progress = load_progress()
        self.options_return_state = return_state
        logger.info("Save file location: %s", save_file_path())
        self.set_state(ApplicationState.OPTIONS)

    def _update_options(self, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self.set_state(self.options_return_state)
                return

        draw_options_screen(
            self.screen,
            self.saved_progress,
            return_to=(
                "pause" if self.options_return_state is ApplicationState.PAUSED
                else "menu"
            ),
        )
        pygame.display.flip()

    def start_new_game(self):
        """A new game starts after the opening cutscene."""
        self.pending_game = ("Level1", ())
        self.cutscene = CutscenePlayer(fps=6.5)
        self.set_state(ApplicationState.OPENING_CUTSCENE)

    def _launch_game(self, level_id, completed_levels=()):
        player = create_player()
        self.game = Game(
            screen=self.screen,
            player=player,
            starting_level_id=level_id,
        )
        self.game.completed_levels.update(completed_levels)
        self.cutscene = None
        self.pending_game = None
        self.set_state(ApplicationState.PLAYING)

    def continue_game(self):
        """Resume from the next uncompleted level, not an in-level snapshot."""
        progress = load_progress()
        if progress is None or progress.game_completed or not progress.next_level_id:
            return
        # Saved level IDs are validated on load; also verify the level exists.
        from pathlib import Path
        level_file = Path(__file__).resolve().parent / "Levels" / f"{progress.next_level_id}.py"
        if not level_file.is_file():
            logger.warning("Saved level %s is not installed", progress.next_level_id)
            return
        self._launch_game(progress.next_level_id, progress.completed_levels)

    def _update_opening_cutscene(self, dt, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                self.cutscene = None
                self.pending_game = None
                self.set_state(ApplicationState.MENU)
                return
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._launch_game(*self.pending_game)
                return
        if self.cutscene.update(dt):
            self._launch_game(*self.pending_game)
            return
        self.cutscene.draw(self.screen)

    def _record_level_completion(self):
        """Save at a level boundary, never during the middle of an encounter."""
        self.game.completed_levels.add(self.game.current_level_id)
        next_id = self.game.level.next_level_id
        progress = SavedProgress(
            next_level_id=next_id,
            completed_levels=tuple(sorted(self.game.completed_levels)),
            game_completed=(next_id is None),
        )
        try:
            save_progress(progress)
            self.saved_progress = progress
            logger.info("Saved progress at level %s -> %s",
                        self.game.current_level_id, next_id)
        except OSError:
            logger.exception("Could not save game progress")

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

            elif self.state is ApplicationState.OPTIONS:
                self._update_options(events)

            elif self.state is ApplicationState.OPENING_CUTSCENE:
                self._update_opening_cutscene(dt, events)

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

            if event.key == pygame.K_c:
                self.continue_game()
                return

            if event.key == pygame.K_o:
                self.open_options(ApplicationState.MENU)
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

        if self.saved_progress and not self.saved_progress.game_completed:
            font = pygame.font.Font(None, 32)
            text = font.render(
                f"Press C to continue {self.saved_progress.next_level_id}",
                True, "white",
            )
            backing = text.get_rect(bottomleft=(16, self.screen.get_height() - 14)).inflate(20, 10)
            pygame.draw.rect(self.screen, "black", backing)
            self.screen.blit(text, text.get_rect(center=backing.center))

        # Menu artwork already contains Enter; overlay only new controls.
        hint_font = pygame.font.Font(None, 30)
        options_hint = hint_font.render("O  Options / Controls", True, "white")
        hint_rect = options_hint.get_rect(
            bottomright=(self.screen.get_width() - 20, self.screen.get_height() - 14)
        )
        backing = hint_rect.inflate(22, 12)
        pygame.draw.rect(self.screen, "black", backing, border_radius=5)
        self.screen.blit(options_hint, hint_rect)

        pygame.display.flip()

    def _update_playing(self, dt, events):
        result = self.game.update(dt, events)

        if result is GameEvent.PAUSE_REQUESTED:
            self.set_state(ApplicationState.PAUSED)
            return

        elif result is GameEvent.LEVEL_COMPLETE:
            self._record_level_completion()
            self._prepare_level_complete_screen()
            self.set_state(ApplicationState.LEVEL_COMPLETE)
            return

        elif result is GameEvent.GAME_COMPLETE:
            self._record_level_completion()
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

            if event.key == pygame.K_o:
                self.open_options(ApplicationState.PAUSED)
                return

        self._draw_centered_screen(
            "Paused",
            (
                "Press Escape to resume",
                "Press O for options and controls",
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

        try:
            source_image = load_intermission_image(filename)
        except (FileNotFoundError, pygame.error) as exc:
            logger.warning("Skipping missing intermission image %s: %s", filename, exc)
            return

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