"""Pixel-style Options / Controls screen for The Adventures of Beowulf.

Uses the same Chakra Petch font as the rest of the UI, but fits text to
fixed keycaps and rows using real font measurements. This avoids crowding
when the default Pygame font is replaced by the taller Chakra Petch.
"""

from __future__ import annotations

import pygame

from Utilities.save_progress import SavedProgress, save_file_path
from Utilities.ui_font import ui_font

VIRTUAL_SIZE = (640, 360)

TAN = (216, 160, 105)
TAN_LIGHT = (238, 190, 132)
BROWN = (105, 57, 47)
BROWN_DARK = (65, 36, 33)
BLACK = (12, 12, 13)
CYAN = (85, 200, 219)
CYAN_DARK = (39, 137, 157)
CREAM = (250, 242, 224)
WHITE = (255, 255, 255)


def _font_to_fit(value: str, max_size: int, max_width: int, max_height: int,
                 *, bold=False):
    """Fit both width and line height; never guess glyph widths."""
    for size in range(max_size, 8, -1):
        font = ui_font(size, bold=bold)
        width, height = font.size(value)
        if width <= max_width and max(height, font.get_linesize()) <= max_height:
            return font
    return ui_font(9, bold=bold)


def _draw_fitted_text(canvas, value: str, x: int, y: int, *,
                      max_width: int, row_height: int, size: int = 14,
                      color=CREAM, bold=False):
    font = _font_to_fit(value, size, max_width, row_height, bold=bold)
    surface = font.render(value, True, color)
    # Center vertically inside the text row, not at a font-dependent top.
    canvas.blit(surface, surface.get_rect(midleft=(x, y + row_height // 2)))


def _pixel_panel(canvas, x, y, width, height, *, top_color=CYAN):
    pygame.draw.rect(canvas, BROWN_DARK, (x + 4, y + 4, width, height))
    pygame.draw.rect(canvas, CREAM, (x - 2, y - 2, width + 4, height + 4))
    pygame.draw.rect(canvas, BROWN, (x, y, width, height))
    pygame.draw.rect(canvas, BLACK, (x + 4, y + 4, width - 8, height - 8))
    pygame.draw.rect(canvas, top_color, (x + 4, y + 4, width - 8, 22))
    pygame.draw.rect(canvas, CYAN_DARK, (x + 4, y + 25, width - 8, 2))


def _draw_keycap(canvas, value: str, x: int, y: int, width: int):
    height = 18
    pygame.draw.rect(canvas, BROWN_DARK, (x + 2, y + 2, width, height))
    pygame.draw.rect(canvas, CREAM, (x, y, width, height))
    pygame.draw.rect(canvas, BLACK, (x + 2, y + 2, width - 4, height - 4))
    font = _font_to_fit(value, 13, width - 10, height - 2, bold=True)
    surface = font.render(value, True, CYAN)
    canvas.blit(surface, surface.get_rect(center=(x + width // 2, y + height // 2)))


def _path_lines(path: str, max_width: int, font: pygame.font.Font) -> list[str]:
    """Wrap a long path by actual pixel width, retaining its filename."""
    lines: list[str] = []
    line = ""
    for char in path:
        candidate = line + char
        if line and font.size(candidate)[0] > max_width:
            lines.append(line)
            line = char
        else:
            line = candidate
    if line:
        lines.append(line)
    if len(lines) > 2:
        tail = path
        while tail and font.size("..." + tail)[0] > max_width:
            tail = tail[1:]
        lines = [lines[0], "..." + tail]
    return lines


def _render_virtual_screen(
    progress: SavedProgress | None,
    return_to: str,
) -> pygame.Surface:
    canvas = pygame.Surface(VIRTUAL_SIZE).convert()
    canvas.fill(TAN)

    pygame.draw.rect(canvas, TAN_LIGHT, (0, 0, 640, 5))
    for x in (5, 15, 25, 605, 615, 625):
        pygame.draw.rect(canvas, CYAN, (x, 74, 5, 5))
    pygame.draw.rect(canvas, BROWN_DARK, (0, 354, 640, 6))

    pygame.draw.rect(canvas, BROWN_DARK, (33, 19, 584, 49))
    pygame.draw.rect(canvas, CREAM, (27, 13, 584, 49))
    pygame.draw.rect(canvas, BLACK, (31, 17, 576, 41))
    _draw_fitted_text(canvas, "OPTIONS & CONTROLS", 43, 20,
                      max_width=505, row_height=28, size=29, bold=True)
    _draw_fitted_text(canvas, "THE ADVENTURES OF BEOWULF", 45, 45,
                      max_width=355, row_height=14, size=13, color=CYAN)
    for bx, by in ((574, 26), (580, 20), (568, 32), (585, 36)):
        pygame.draw.rect(canvas, CYAN, (bx, by, 5, 5))

    gameplay = (
        ("MOVE LEFT", "A / LEFT"),
        ("MOVE RIGHT", "D / RIGHT"),
        ("MOVE UP", "W / UP"),
        ("MOVE DOWN", "S / DOWN"),
        ("JUMP", "SPACE / SHIFT"),
        ("BARK", "B / E"),
        ("PAUSE", "ESC"),
    )
    menu = (
        ("NAVIGATE", "ARROWS"),
        ("SELECT", "ENTER"),
        ("CONTINUE", "C"),
        ("OPTIONS", "O"),
        ("SKIP INTRO", "ENTER / SPACE"),
        ("PAUSE -> MENU", "M"),
        ("BACK / RESUME", "ESC / BKSP"),
    )

    for px, width, heading, rows in (
        (25, 288, "DOG CONTROLS", gameplay),
        (329, 286, "MENU CONTROLS", menu),
    ):
        _pixel_panel(canvas, px, 81, width, 171)
        _draw_fitted_text(canvas, heading, px + 12, 87,
                          max_width=width - 25, row_height=19, size=18,
                          color=BLACK, bold=True)
        for i, (label, key) in enumerate(rows):
            y = 109 + i * 19
            _draw_fitted_text(canvas, label, px + 12, y,
                              max_width=122, row_height=18, size=14,
                              color=CREAM)
            _draw_keycap(canvas, key, px + 143, y, width - 158)

    _draw_fitted_text(canvas, "UP / DOWN: LEVEL DEPENDENT", 39, 240,
                      max_width=267, row_height=12, size=10, color=CYAN)

    # Separate header/status/path rows so Windows save paths cannot collide
    # with labels when the font metrics differ from Pygame's default.
    _pixel_panel(canvas, 25, 264, 590, 75, top_color=TAN_LIGHT)
    _draw_fitted_text(canvas, "SAVE PROGRESS", 39, 269,
                      max_width=540, row_height=19, size=17, color=BLACK, bold=True)

    if progress is None:
        status = "NO SAVE YET - COMPLETE A LEVEL TO SAVE"
    elif progress.game_completed:
        status = f"GAME COMPLETE!  {len(progress.completed_levels)} LEVELS CLEARED"
    else:
        level = progress.next_level_id or "UNKNOWN"
        status = f"NEXT: {level}   |   {len(progress.completed_levels)} LEVELS CLEARED"
    _draw_fitted_text(canvas, status, 40, 291,
                      max_width=555, row_height=16, size=14, color=WHITE)

    _draw_fitted_text(canvas, "SAVE PATH:", 40, 308,
                      max_width=75, row_height=14, size=11, color=CYAN)
    path_font = _font_to_fit("ABCDEFGHIJKLMNOPQRSTUVWXYZ", 11, 440, 14)
    lines = _path_lines(str(save_file_path()), 474, path_font)
    for i, line in enumerate(lines):
        _draw_fitted_text(canvas, line, 118, 308 + 14 * i,
                          max_width=475, row_height=14, size=11, color=CREAM)

    destination = "PAUSE" if return_to == "pause" else "MENU"
    _draw_fitted_text(canvas, f"ESC / BACKSPACE - RETURN TO {destination}", 28, 343,
                      max_width=572, row_height=15, size=12, color=BLACK, bold=True)
    return canvas


def draw_options_screen(
    screen: pygame.Surface,
    progress: SavedProgress | None,
    *,
    return_to: str = "menu",
) -> None:
    virtual = _render_virtual_screen(progress, return_to)
    sw, sh = screen.get_size()
    vw, vh = VIRTUAL_SIZE
    scale = min(sw / vw, sh / vh)
    out_size = (max(1, round(vw * scale)), max(1, round(vh * scale)))
    result = pygame.transform.scale(virtual, out_size)
    screen.fill(BROWN_DARK)
    screen.blit(result, result.get_rect(center=screen.get_rect().center))
