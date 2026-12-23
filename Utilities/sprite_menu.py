"""Animated, keyboard-navigable menu based on horizontal Pixelorama strips.

Each selectable action has a normal and a highlighted frame. The highlight
pulses by alternating between them, without creating extra menu artwork.
"""

from __future__ import annotations

from pathlib import Path

import pygame

from Utilities.animation import (
    AnimationClip,
    AnimationController,
    load_horizontal_spritesheet,
)


SCREEN_ART_DIR = Path(__file__).resolve().parents[1] / "Image" / "Screens"
MENU_FRAME_SIZE = (1280, 720)

_KEY_DIRECTIONS = {
    pygame.K_UP: "up",
    pygame.K_DOWN: "down",
    pygame.K_LEFT: "left",
    pygame.K_RIGHT: "right",
}


class SpriteMenu:
    """Maintain one selection and display the matching animated menu frames.

    option_frames: {option_name: (normal_frame_index, highlight_frame_index)}
    neighbors: {option_name: {"up"|"down"|"left"|"right": option_name}}

    A choice can be disabled, for example Continue before any game is saved.
    Navigation skips disabled choices.
    """

    def __init__(
        self,
        filename: str,
        *,
        option_frames: dict[str, tuple[int, int]],
        neighbors: dict[str, dict[str, str]],
        initial: str,
        screen_size: tuple[int, int],
        background_color: tuple[int, int, int] = (0, 0, 0),
    ):
        source_frames = load_horizontal_spritesheet(
            SCREEN_ART_DIR / filename,
            frame_width=MENU_FRAME_SIZE[0],
            frame_height=MENU_FRAME_SIZE[1],
        )
        sw, sh = screen_size
        iw, ih = MENU_FRAME_SIZE
        scale = min(sw / iw, sh / ih)
        target_size = (max(1, round(iw * scale)), max(1, round(ih * scale)))

        # Scale only once, and use nearest-neighbor for crisp pixel art.
        self.frames = [
            pygame.transform.scale(frame, target_size)
            if frame.get_size() != target_size else frame
            for frame in source_frames
        ]
        self.target_size = target_size
        self.background_color = background_color
        self.option_frames = dict(option_frames)
        self.neighbors = neighbors
        self.disabled: set[str] = set()
        self.animator = AnimationController()

        for option, (normal_index, highlighted_index) in self.option_frames.items():
            if not (0 <= normal_index < len(self.frames)):
                raise ValueError(f"Invalid normal frame for {option}: {normal_index}")
            if not (0 <= highlighted_index < len(self.frames)):
                raise ValueError(f"Invalid highlighted frame for {option}: {highlighted_index}")

            # Selected for 4/5 of each 0.83 s cycle; brief blink otherwise.
            clip_frames = [self.frames[highlighted_index]] * 4 + [self.frames[normal_index]]
            self.animator.add(
                option,
                AnimationClip(frames=clip_frames, fps=6.0, loop=True),
            )

        self.selected = initial
        self.reset(initial)

    def reset(self, initial: str):
        if initial not in self.option_frames:
            raise ValueError(f"Unknown menu option: {initial}")
        self.selected = initial
        self.animator.play(initial, restart=True)

    def set_enabled(self, option: str, enabled: bool):
        if option not in self.option_frames:
            raise ValueError(f"Unknown menu option: {option}")
        if enabled:
            self.disabled.discard(option)
        else:
            self.disabled.add(option)

    def select(self, option: str) -> bool:
        if option not in self.option_frames or option in self.disabled:
            return False
        if option == self.selected:
            return False
        self.selected = option
        self.animator.play(option, restart=True)
        return True

    def navigate(self, direction: str) -> bool:
        """Choose the next enabled option following the directional graph."""
        candidate = self.selected
        for _ in range(len(self.option_frames)):
            candidate = self.neighbors.get(candidate, {}).get(direction)
            if candidate is None or candidate == self.selected:
                return False
            if candidate not in self.disabled:
                return self.select(candidate)
        return False

    def handle_arrow(self, key: int) -> bool:
        direction = _KEY_DIRECTIONS.get(key)
        return self.navigate(direction) if direction is not None else False

    def update(self, dt: float):
        self.animator.update(dt)

    def draw(self, screen: pygame.Surface):
        frame = self.animator.get_frame()
        screen.fill(self.background_color)
        screen.blit(frame, frame.get_rect(center=screen.get_rect().center))
