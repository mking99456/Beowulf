"""Small, pixel-style chapter cards shown between the game's story acts."""

import pygame
from Utilities.ui_font import ui_font

# Draw at half resolution and enlarge with nearest-neighbor scaling.
VIRTUAL_SIZE = (640, 360)
CREAM = (251, 241, 221)
INK = (35, 25, 26)


def _centered(canvas, text, font, center_x, top, color):
    surface = font.render(text, False, color)
    canvas.blit(surface, surface.get_rect(midtop=(center_x, top)))


def draw_chapter_screen(screen: pygame.Surface, chapter, elapsed: float):
    """Draw a chapter announcement (no Pygame display.flip here)."""
    canvas = pygame.Surface(VIRTUAL_SIZE)
    canvas.fill(chapter.background_color)
    w, h = VIRTUAL_SIZE

    # 8-bit-inspired square borders and corner accents; no rounded panels.
    pygame.draw.rect(canvas, INK, (35, 38, 570, 282), 6)
    pygame.draw.rect(canvas, chapter.accent_color, (47, 50, 546, 258), 5)
    for x in range(60, 581, 36):
        pygame.draw.rect(canvas, chapter.accent_color, (x, 23, 13, 9))
        pygame.draw.rect(canvas, chapter.accent_color, (x, 328, 13, 9))

    label = ui_font(40, bold=True)
    title = ui_font(49, bold=True)
    subtitle = ui_font(27)
    prompt = ui_font(24)
    _centered(canvas, f"ACT {chapter.number}", label, w // 2, 71, CREAM)

    top = 126 if len(chapter.title_lines) == 2 else 143
    for line in chapter.title_lines:
        _centered(canvas, line, title, w // 2, top, CREAM)
        top += 49

    _centered(canvas, chapter.subtitle, subtitle, w // 2, 244, CREAM)

    # Blink at a slow cadence; only keyboard input advances the card.
    if int(elapsed * 2.5) % 2 == 0:
        _centered(canvas, "PRESS ENTER OR SPACE TO CONTINUE", prompt, w // 2, 287, CREAM)

    scaled = pygame.transform.scale(canvas, screen.get_size())
    screen.blit(scaled, (0, 0))
