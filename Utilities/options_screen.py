"""Pixel-style Options / Controls page for The Adventures of Beowulf.

Uses only pygame; no additional font or image asset is required.
Draws to a small virtual canvas and enlarges it without smoothing for
an intentionally retro, pixelated appearance.

Keyboard descriptions match input.py (December 2026).
"""

from __future__ import annotations

from functools import lru_cache

import pygame

from Utilities.save_progress import SavedProgress, save_file_path


# A 2x enlargement produces a crisp 1280 x 720 screen.
VIRTUAL_SIZE = (640, 360)

# Colors sampled/approximated from the game's existing title-screen art.
TAN = (216, 160, 105)
TAN_LIGHT = (238, 190, 132)
BROWN = (105, 57, 47)
BROWN_DARK = (65, 36, 33)
BLACK = (12, 12, 13)
CYAN = (85, 200, 219)
CYAN_DARK = (39, 137, 157)
CREAM = (250, 242, 224)
WHITE = (255, 255, 255)


@lru_cache(maxsize=16)
def _font(size: int, bold: bool = False) -> pygame.font.Font:
    """Default Pygame font, rendered un-antialiased at low resolution."""
    result = pygame.font.Font(None, size)
    result.set_bold(bold)
    return result


def _text(
    canvas: pygame.Surface,
    value: str,
    x: int,
    y: int,
    *,
    size: int = 14,
    color: tuple[int, int, int] = CREAM,
    bold: bool = False,
) -> None:
    surface = _font(size, bold).render(value, False, color)
    canvas.blit(surface, (x, y))


def _pixel_panel(
    canvas: pygame.Surface,
    x: int,
    y: int,
    width: int,
    height: int,
    *,
    top_color: tuple[int, int, int] = CYAN,
) -> None:
    """Square, layered borders like the sign in the opening menu."""
    pygame.draw.rect(canvas, BROWN_DARK, (x + 4, y + 4, width, height))
    pygame.draw.rect(canvas, CREAM, (x - 2, y - 2, width + 4, height + 4))
    pygame.draw.rect(canvas, BROWN, (x, y, width, height))
    pygame.draw.rect(canvas, BLACK, (x + 4, y + 4, width - 8, height - 8))
    pygame.draw.rect(canvas, top_color, (x + 4, y + 4, width - 8, 22))
    pygame.draw.rect(canvas, CYAN_DARK, (x + 4, y + 25, width - 8, 2))


def _draw_keycap(canvas: pygame.Surface, value: str, x: int, y: int, w: int) -> None:
    """Pixel-outline keyboard label; text isn't interactive."""
    pygame.draw.rect(canvas, BROWN_DARK, (x + 2, y + 2, w, 15))
    pygame.draw.rect(canvas, CREAM, (x, y, w, 15))
    pygame.draw.rect(canvas, BLACK, (x + 2, y + 2, w - 4, 11))
    _text(canvas, value, x + 7, y + 2, size=13, color=CYAN, bold=True)


def _path_lines(path: str, max_width: int, font: pygame.font.Font) -> list[str]:
    """Wrap even long paths with no spaces, without cutting off the file name."""
    lines: list[str] = []
    current = ""
    for character in path:
        candidate = current + character
        if current and font.size(candidate)[0] > max_width:
            lines.append(current)
            current = character
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def _render_virtual_screen(
    progress: SavedProgress | None,
    return_to: str,
) -> pygame.Surface:
    canvas = pygame.Surface(VIRTUAL_SIZE).convert()
    canvas.fill(TAN)

    # Low-resolution square motifs, echoing the menu's cyan window.
    pygame.draw.rect(canvas, TAN_LIGHT, (0, 0, 640, 5))
    for x in (5, 15, 25, 605, 615, 625):
        pygame.draw.rect(canvas, CYAN, (x, 74, 5, 5))
    pygame.draw.rect(canvas, BROWN_DARK, (0, 354, 640, 6))

    # Title card: blocky cream border, dark interior, no rounded corners.
    pygame.draw.rect(canvas, BROWN_DARK, (33, 19, 584, 49))
    pygame.draw.rect(canvas, CREAM, (27, 13, 584, 49))
    pygame.draw.rect(canvas, BLACK, (31, 17, 576, 41))
    _text(canvas, "OPTIONS & CONTROLS", 43, 19, size=31, bold=True)
    _text(canvas, "THE ADVENTURES OF BEOWULF", 45, 45, size=14, color=CYAN)

    # Decorative pixel cross, inspired by the menu artwork.
    for bx, by in ((574, 26), (580, 20), (568, 32), (585, 36)):
        pygame.draw.rect(canvas, CYAN, (bx, by, 5, 5))

    # Controls are derived from input.py; labels emphasize the actual keys.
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
        _text(canvas, heading, px + 12, 87, size=18, color=BLACK, bold=True)
        for i, (label, key) in enumerate(rows):
            y = 112 + i * 18
            _text(canvas, label, px + 12, y + 1, size=14, color=CREAM)
            _draw_keycap(canvas, key, px + 143, y, width - 158)

    _text(canvas, "UP / DOWN: LEVEL DEPENDENT", 39, 241, size=11, color=CYAN)

    # Progress information: one additional in-world sign.
    _pixel_panel(canvas, 25, 264, 590, 72, top_color=TAN_LIGHT)
    _text(canvas, "SAVE PROGRESS", 39, 270, size=17, color=BLACK, bold=True)

    if progress is None:
        status = "NO SAVE YET - COMPLETE A LEVEL TO SAVE"
    elif progress.game_completed:
        status = f"GAME COMPLETE!  {len(progress.completed_levels)} LEVELS CLEARED"
    else:
        level = progress.next_level_id or "UNKNOWN"
        status = f"NEXT: {level}   |   {len(progress.completed_levels)} LEVELS CLEARED"
    _text(canvas, status, 40, 291, size=14, color=WHITE)

    _text(canvas, "SAVE FILE:", 40, 308, size=12, color=CYAN)
    path = str(save_file_path())
    path_font = _font(12)
    # Avoid emitting a name or home path off-screen on small displays.
    lines = _path_lines(path, max_width=485, font=path_font)
    for i, line in enumerate(lines[:2]):
        _text(canvas, line, 112 if i == 0 else 40, 307 + i * 12,
              size=12, color=CREAM)

    destination = "PAUSE SCREEN" if return_to == "pause" else "MAIN MENU"
    _text(canvas, f"ESC / BACKSPACE  -  RETURN TO {destination}",
          28, 342, size=14, color=BLACK, bold=True)
    return canvas


def draw_options_screen(
    screen: pygame.Surface,
    progress: SavedProgress | None,
    *,
    return_to: str = "menu",
) -> None:
    """Render pixel-style Options screen. Caller performs pygame.display.flip()."""
    virtual = _render_virtual_screen(progress, return_to)

    sw, sh = screen.get_size()
    vw, vh = VIRTUAL_SIZE
    scale = min(sw / vw, sh / vh)
    out_size = (max(1, round(vw * scale)), max(1, round(vh * scale)))

    # Pygame transform.scale (not smoothscale) preserves sharp pixel edges.
    result = pygame.transform.scale(virtual, out_size)
    screen.fill(BROWN_DARK)
    screen.blit(result, result.get_rect(center=screen.get_rect().center))
