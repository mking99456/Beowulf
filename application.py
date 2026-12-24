# application.py

import pygame
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

from Config.config import SCREEN
from enum import Enum, auto

from game import Game, GameEvent
from Entities.player_factory import create_player
from Utilities.cutscene import CutscenePlayer
from Utilities.save_progress import SavedProgress, load_progress, save_progress, save_file_path
from Utilities.options_screen import draw_options_screen
from Utilities.chapter_screen import draw_chapter_screen
from Utilities.level_label import draw_level_label
from Utilities.ui_font import ui_font
from Config.campaign import CHAPTER_STARTS, next_uncompleted_level, resume_level

from Utilities.sprite_menu import SpriteMenu
from Utilities.animation import (
    AnimationClip,
    AnimationController,
    load_horizontal_spritesheet,
)

import random
from Utilities.screen_art import load_intermission_image, fit_image_to_screen, draw_centered_image

class ApplicationState(Enum):
    TITLE = auto()
    MENU = auto()
    OPTIONS = auto()
    OPENING_CUTSCENE = auto()
    BOSS_CUTSCENE = auto()
    CHAPTER_ANNOUNCEMENT = auto()
    PLAYING = auto()
    PAUSED = auto()
    LEVEL_COMPLETE = auto()
    GAME_COMPLETE = auto()
    SOUNDS = auto()
    EXITING = auto()


class Application:
    def __init__(self, screen, clock):
        self.screen = screen
        self.clock = clock

        self.state = ApplicationState.TITLE
        self.game = None
        self.saved_progress = load_progress()
        self.pending_game = None
        self.cutscene = None
        self._resumed_from_save = False
        self._saved_next_level = None
        self.chapter = None
        self.chapter_elapsed = 0.0
        self.options_return_state = ApplicationState.MENU

        self.level_complete_image = None
        self.level_complete_caption = None
        self.game_complete_image = None

        # Original animated title: two 1280x720 panels in a horizontal strip.
        title_sheet = (
            Path(__file__).resolve().parent
            / "Image" / "Screens" / "menuscreen.png"
        )
        title_frames = load_horizontal_spritesheet(
            title_sheet,
            frame_width=1280,
            frame_height=720,
            frame_count=2,
        )

        # Scale once; nearest-neighbor maintains the game's pixel-art style.
        screen_w, screen_h = self.screen.get_size()
        scale = min(screen_w / 1280, screen_h / 720)
        title_size = (max(1, round(1280 * scale)),
                      max(1, round(720 * scale)))
        if title_size != (1280, 720):
            title_frames = [
                pygame.transform.scale(frame, title_size)
                for frame in title_frames
            ]

        self.title_animator = AnimationController()
        self.title_animator.add(
            "title",
            AnimationClip(frames=title_frames, fps=2.0, loop=True),
        )
        self.title_animator.play("title")

        # menu buttons: 3 choices x (unhighlighted, highlighted) frames.
        self.main_menu = SpriteMenu(
            "menuscreen_buttons.png",
            option_frames={
                "new_game": (0, 1),
                "continue": (2, 3),
                "back": (4, 5),
            },
            neighbors={
                "new_game": {"up": "back", "down": "continue"},
                "continue": {"up": "new_game", "down": "back"},
                "back": {"up": "continue", "down": "new_game"},
            },
            initial="new_game",
            screen_size=self.screen.get_size(),
            background_color=(216, 160, 105),
        )

        # Pause art: frame 0 = no highlight, frames 1-4 =
        # Controls, Sounds, Resume, Exit (respectively).
        self.pause_menu = SpriteMenu(
            "paused_menu.png",
            option_frames={
                "resume": (0, 3),
                "controls": (0, 1),
                "sounds": (0, 2),
                "exit": (0, 4),
            },
            neighbors={
                "resume": {"up": "exit", "down": "controls", "left": "controls", "right": "sounds"},
                "controls": {"up": "resume", "down": "exit", "left": "sounds", "right": "sounds"},
                "sounds": {"up": "resume", "down": "exit", "left": "controls", "right": "controls"},
                "exit": {"up": "controls", "down": "resume", "left": "controls", "right": "sounds"},
            },
            initial="resume",
            screen_size=self.screen.get_size(),
            background_color=(56, 56, 60),
        )

    def set_state(self, new_state: ApplicationState):
        if new_state is self.state:
            return

        logger.info(
            "Application state: %s -> %s",
            self.state.name,
            new_state.name,
        )

        previous = self.state
        self.state = new_state

        if new_state is ApplicationState.TITLE:
            self.title_animator.play("title", restart=True)
        elif new_state is ApplicationState.MENU:
            self.saved_progress = load_progress()
            self.main_menu.reset("new_game")
        elif new_state is ApplicationState.PAUSED and previous is ApplicationState.PLAYING:
            self.pause_menu.reset("resume")
        elif new_state is ApplicationState.GAME_COMPLETE:
            self._prepare_game_complete_photo()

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

    def _enter_chapter_or_gameplay(self, level_id):
        """Only the first level of each act gets a chapter card."""
        self.chapter = CHAPTER_STARTS.get(level_id)
        if self.chapter is not None:
            self.chapter_elapsed = 0.0
            self.set_state(ApplicationState.CHAPTER_ANNOUNCEMENT)
        else:
            self.set_state(ApplicationState.PLAYING)

    def _update_chapter_announcement(self, dt, events):
        for event in events:
            if (event.type == pygame.KEYDOWN and
                    event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)):
                self.set_state(ApplicationState.PLAYING)
                return
        # The chapter card remains visible until Enter or Space is pressed.
        self.chapter_elapsed += max(0.0, dt)
        draw_chapter_screen(self.screen, self.chapter, self.chapter_elapsed)
        pygame.display.flip()

    def _launch_game(self, level_id, completed_levels=(), *, from_save=False):
        player = create_player()
        self.game = Game(
            screen=self.screen,
            player=player,
            starting_level_id=level_id,
        )
        self.game.completed_levels.update(completed_levels)
        self._resumed_from_save = from_save
        self._saved_next_level = None
        self.cutscene = None
        self.pending_game = None
        self._enter_chapter_or_gameplay(level_id)

    def continue_game(self):
        """Resume from the next uncompleted level, not an in-level snapshot."""
        progress = load_progress()
        if progress is None:
            return
        # v1 save IDs are remapped while loading; resume at the first
        # unfinished level in the newly numbered campaign.
        checkpoint = resume_level(progress)
        if checkpoint is None:
            return
        # Levels are imported dynamically. In a frozen Windows build the
        # modules live in PyInstaller's Python archive, not loose .py files.
        from importlib.util import find_spec
        if find_spec(f"Levels.{checkpoint}") is None:
            logger.warning("Saved level %s is not installed", checkpoint)
            return
        if checkpoint != progress.next_level_id:
            logger.info(
                "Campaign reordered: saved checkpoint %s resumes at %s "
                "(completed levels preserved)",
                progress.next_level_id, checkpoint,
            )
        self._launch_game(
            checkpoint, progress.completed_levels, from_save=True,
        )
        # When Continue enters the final boss directly (for example after
        # saving at the Level 14 boundary), introduce the boss before play.
        # The transition from Level 14 already uses this same cutscene hook.
        if checkpoint == "Level15":
            self._maybe_start_boss_cutscene()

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

    def _maybe_start_boss_cutscene(self) -> bool:
        """Introduce Level 15 with the exported ending-cutscene artwork.

        Source art: Image/Cutscenes/ending_cutscene.png (50 frames).
        Exported art: Image/Cutscenes/boss_intro_frames/frame_000.png, ...
        The Windows asset-staging check requires all 50 numbered PNGs.
        """
        folder = (Path(__file__).resolve().parent
                  / "Image" / "Cutscenes" / "boss_intro_frames")
        frames = sorted(folder.glob("frame_*.png"))
        if not frames:
            logger.warning(
                "Boss introduction frames not found in %s. "
                "Run scripts/split_ending_cutscene.py to export them.", folder,
            )
            return False
        if len(frames) != 50 or any(
            not (folder / f"frame_{i:03d}.png").is_file()
            for i in range(50)
        ):
            logger.warning(
                "Boss introduction has %s frames but requires all 50 "
                "consecutive frame_000.png through frame_049.png; "
                "skipping incomplete cutscene.", len(frames),
            )
            return False
        self.cutscene = CutscenePlayer(frames_dir=folder, fps=6.5)
        self.set_state(ApplicationState.BOSS_CUTSCENE)
        logger.info("Playing pre-boss cutscene (%s frames)", len(frames))
        return True

    def _update_boss_cutscene(self, dt, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                # Escape skips directly into the already-loaded boss level.
                self.cutscene = None
                self.set_state(ApplicationState.PLAYING)
                return
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.cutscene = None
                self.set_state(ApplicationState.PLAYING)
                return
        if self.cutscene.update(dt):
            self.cutscene = None
            self.set_state(ApplicationState.PLAYING)
        else:
            self.cutscene.draw(self.screen)

    def _record_level_completion(self):
        """Save at a level boundary, never during the middle of an encounter."""
        self.game.completed_levels.add(self.game.current_level_id)
        next_id = (
            next_uncompleted_level(self.game.completed_levels)
            if self._resumed_from_save
            else self.game.level.next_level_id
        )
        self._saved_next_level = next_id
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

            if self.state is ApplicationState.TITLE:
                self._update_title(dt, events)

            elif self.state is ApplicationState.MENU:
                self._update_menu(dt, events)

            elif self.state is ApplicationState.OPTIONS:
                self._update_options(events)

            elif self.state is ApplicationState.OPENING_CUTSCENE:
                self._update_opening_cutscene(dt, events)

            elif self.state is ApplicationState.BOSS_CUTSCENE:
                self._update_boss_cutscene(dt, events)

            elif self.state is ApplicationState.CHAPTER_ANNOUNCEMENT:
                self._update_chapter_announcement(dt, events)

            elif self.state is ApplicationState.PLAYING:
                self._update_playing(dt, events)

            elif self.state is ApplicationState.PAUSED:
                self._update_pause_menu(dt, events)

            elif self.state is ApplicationState.LEVEL_COMPLETE:
                self._update_level_complete_screen(events)

            elif self.state is ApplicationState.GAME_COMPLETE:
                self._update_game_complete_screen(events)

            elif self.state is ApplicationState.SOUNDS:
                self._update_sounds(events)

    def _update_title(self, dt, events):
        """Original animated title; Enter/Space opens the selection menu."""
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.set_state(ApplicationState.MENU)
                return
            if event.key == pygame.K_ESCAPE:
                self.set_state(ApplicationState.EXITING)
                return

        self.title_animator.update(dt)
        self.screen.fill((216, 160, 105))
        frame = self.title_animator.get_frame()
        self.screen.blit(
            frame,
            frame.get_rect(center=self.screen.get_rect().center),
        )
        pygame.display.flip()

    def _continue_available(self):
        """Continue is selectable only when a usable checkpoint exists."""
        progress = self.saved_progress
        level_id = resume_level(progress)
        if level_id is None:
            return False
        level_path = Path(__file__).resolve().parent / "Levels" / f"{level_id}.py"
        return level_path.is_file()

    def _activate_main_menu_option(self):
        if self.main_menu.selected == "new_game":
            self.start_new_game()
        elif self.main_menu.selected == "continue":
            self.continue_game()
        elif self.main_menu.selected == "back":
            self.set_state(ApplicationState.TITLE)

    def _update_menu(self, dt, events):
        self.main_menu.set_enabled("continue", self._continue_available())

        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in (pygame.K_UP, pygame.K_DOWN):
                self.main_menu.handle_arrow(event.key)
            elif event.key == pygame.K_RETURN:
                self._activate_main_menu_option()
                if self.state is not ApplicationState.MENU:
                    return
            elif event.key == pygame.K_c:
                self.continue_game()
                if self.state is not ApplicationState.MENU:
                    return
            elif event.key == pygame.K_o:
                self.open_options(ApplicationState.MENU)
                return
            elif event.key == pygame.K_ESCAPE:
                self.set_state(ApplicationState.TITLE)
                return

        self.main_menu.update(dt)
        self.main_menu.draw(self.screen)

        # Retain access to the separate Options screen without changing
        # the hand-drawn 3-choice menu artwork.
        hint_font = ui_font(27)
        hint = hint_font.render(
            "UP/DOWN: CHOOSE   ENTER: SELECT   O: OPTIONS", False, "white"
        )
        hint_rect = hint.get_rect(bottomright=(
            self.screen.get_width() - 16, self.screen.get_height() - 13
        ))
        pygame.draw.rect(self.screen, (12, 12, 13), hint_rect.inflate(14, 10))
        self.screen.blit(hint, hint_rect)

        if self._continue_available():
            status_text = f"Continue: {resume_level(self.saved_progress)}"
        else:
            status_text = "Continue unlocks after completing a level"
        status = hint_font.render(status_text, False, "white")
        status_rect = status.get_rect(bottomleft=(16, self.screen.get_height() - 13))
        pygame.draw.rect(self.screen, (12, 12, 13), status_rect.inflate(14, 10))
        self.screen.blit(status, status_rect)

        pygame.display.flip()

    def _update_playing(self, dt, events):
        result = self.game.update(dt, events)

        if result is GameEvent.PAUSE_REQUESTED:
            self.set_state(ApplicationState.PAUSED)
            return

        elif result is GameEvent.LEVEL_COMPLETE:
            self._record_level_completion()
            self._prepare_level_complete_screen()
            # An older save may already contain later completed levels.
            if self._resumed_from_save and self._saved_next_level is None:
                self.set_state(ApplicationState.GAME_COMPLETE)
            else:
                self.set_state(ApplicationState.LEVEL_COMPLETE)
            return

        elif result is GameEvent.GAME_COMPLETE:
            self._record_level_completion()
            # Final levels can use the same Beowulf photo library.
            self._prepare_level_complete_screen()
            self.set_state(ApplicationState.GAME_COMPLETE)
            return

        self.game.render()

    def _activate_pause_menu_option(self):
        selected = self.pause_menu.selected
        if selected == "resume":
            self.set_state(ApplicationState.PLAYING)
        elif selected == "controls":
            self.open_options(ApplicationState.PAUSED)
        elif selected == "sounds":
            self.set_state(ApplicationState.SOUNDS)
        elif selected == "exit":
            # Return to the main menu; autosaved progress remains intact.
            self.game = None
            self.set_state(ApplicationState.MENU)

    def _update_pause_menu(self, dt, events):
        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            if event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                self.pause_menu.handle_arrow(event.key)
            elif event.key == pygame.K_RETURN:
                self._activate_pause_menu_option()
                if self.state is not ApplicationState.PAUSED:
                    return
            elif event.key == pygame.K_ESCAPE:
                self.set_state(ApplicationState.PLAYING)
                return
            elif event.key == pygame.K_m:
                self.game = None
                self.set_state(ApplicationState.MENU)
                return
            elif event.key == pygame.K_o:
                self.pause_menu.select("controls")
                self.open_options(ApplicationState.PAUSED)
                return
            elif event.key == pygame.K_s:
                self.pause_menu.select("sounds")
                self.set_state(ApplicationState.SOUNDS)
                return

        self.pause_menu.update(dt)
        self.pause_menu.draw(self.screen)
        if self.game is not None:
            draw_level_label(
                self.screen,
                self.game.level.level_id,
                self.game.level.display_name,
            )
        pygame.display.flip()

    def _update_sounds(self, events):
        """Temporary destination for the Sounds menu button.

        A dedicated audio system is not implemented yet; do not show
        nonfunctional mute/volume controls.
        """
        for event in events:
            if event.type == pygame.KEYDOWN and event.key in (
                pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_RETURN
            ):
                self.set_state(ApplicationState.PAUSED)
                return

        self._draw_centered_screen(
            "Sounds",
            (
                "Music and sound effects are coming later.",
                "Press Enter or Escape to return to Pause.",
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

        title_font = ui_font(56, bold=True)

        body_font = ui_font(32)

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
                # On an old checkpoint, skip levels already completed
                # in the new story order, without discarding their record.
                next_id = self._saved_next_level
                if (self._resumed_from_save and next_id is not None
                        and next_id != self.game.level.next_level_id):
                    self.game.completed_levels.add(self.game.current_level_id)
                    self.game.load_level(next_id)
                else:
                    self.game.advance_level()

                # Clear intermission data now that it is over.
                self.level_complete_image = None
                self.level_complete_caption = None

                if (self.game.current_level_id == "Level15"
                        and self._maybe_start_boss_cutscene()):
                    return
                self._enter_chapter_or_gameplay(self.game.current_level_id)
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

        self._draw_game_complete_photo_screen()

    def _prepare_game_complete_photo(self):
        """Load the real birthday-hat photograph once on victory."""
        self.game_complete_image = None
        filename = "Party_Hat.JPEG"
        try:
            source = load_intermission_image(filename)
            self.game_complete_image = fit_image_to_screen(
                source, self.screen.get_size()
            )
        except (FileNotFoundError, pygame.error) as exc:
            logger.warning("Victory photograph unavailable (%s): %s", filename, exc)

    def _draw_game_complete_photo_screen(self):
        """Show the real birthday-hat photograph with the victory caption."""
        self.screen.fill((35, 25, 26))
        if self.game_complete_image is not None:
            draw_centered_image(self.screen, self.game_complete_image)

        width, height = self.screen.get_size()
        banner_height = min(160, height)
        banner = pygame.Surface((width, banner_height), pygame.SRCALPHA)
        banner.fill((0, 0, 0, 175))
        self.screen.blit(banner, (0, height - banner_height))

        title = ui_font(56, bold=True).render(
            "Adventure Complete!", True, "white"
        )
        self.screen.blit(title, title.get_rect(center=(width // 2, height - banner_height + 37)))

        caption = self.level_complete_caption or "Beowulf made it home!"
        subtitle = ui_font(29).render(caption, True, "white")
        self.screen.blit(subtitle, subtitle.get_rect(center=(width // 2, height - banner_height + 82)))

        prompt = ui_font(28).render(
            "Enter: Main menu    Esc: Quit", True, "white"
        )
        self.screen.blit(prompt, prompt.get_rect(center=(width // 2, height - 25)))
        pygame.display.flip()

    def _draw_centered_screen(
        self,
        title,
        instructions,
    ):
        self.screen.fill("black")

        title_font = ui_font(72, bold=True)
        body_font = ui_font(36)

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