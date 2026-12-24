"""Retro chapter cards with layouts measured using the active UI font.

Chakra Petch has taller/wider letterforms than Pygame's default font.
Measure the rendered glyphs, rather than positioning lines with assumed
pixel heights; this keeps every act card readable with either font.
"""

import pygame
from Utilities.ui_font import ui_font

VIRTUAL_SIZE = (640, 360)
CREAM = (251, 241, 221)
INK = (35, 25, 26)


def _fit_font(text: str, maximum: int, width: int, height: int, *, bold=False):
    """Choose the largest size that fits both available dimensions."""
    for size in range(maximum, 10, -1):
        font = ui_font(size, bold=bold)
        measured_width, measured_height = font.size(text)
        if measured_width <= width and max(measured_height, font.get_linesize()) <= height:
            return font
    return ui_font(11, bold=bold)


def _center_text(canvas, text: str, font, area: pygame.Rect, color):
    surface = font.render(text, True, color)
    canvas.blit(surface, surface.get_rect(center=area.center))


def draw_chapter_screen(screen: pygame.Surface, chapter, elapsed: float):
    """Render an act card; advancing on Enter/Space belongs to Application."""
    canvas = pygame.Surface(VIRTUAL_SIZE)
    canvas.fill(chapter.background_color)
    w, _ = VIRTUAL_SIZE

    pygame.draw.rect(canvas, INK, (35, 38, 570, 282), 6)
    pygame.draw.rect(canvas, chapter.accent_color, (47, 50, 546, 258), 5)
    for x in range(60, 581, 36):
        pygame.draw.rect(canvas, chapter.accent_color, (x, 23, 13, 9))
        pygame.draw.rect(canvas, chapter.accent_color, (x, 328, 13, 9))

    # Explicit non-overlapping text regions inside the chapter panel.
    label_box = pygame.Rect(70, 68, 500, 45)
    title_box = pygame.Rect(70, 117, 500, 113)
    subtitle_box = pygame.Rect(67, 233, 506, 38)
    prompt_box = pygame.Rect(65, 278, 510, 28)

    label = f"ACT {chapter.number}"
    _center_text(
        canvas, label,
        _fit_font(label, 34, label_box.width, label_box.height, bold=True),
        label_box, CREAM,
    )

    lines = chapter.title_lines
    gap = 3 if len(lines) > 1 else 0
    max_line_height = (title_box.height - gap * (len(lines) - 1)) // len(lines)
    # Shared type size for all title lines, independent of their lengths.
    title_font = next(
        (
            ui_font(size, bold=True)
            for size in range(48, 10, -1)
            if all(
                ui_font(size, bold=True).size(line)[0] <= title_box.width
                for line in lines
            ) and ui_font(size, bold=True).get_linesize() <= max_line_height
        ),
        ui_font(11, bold=True),
    )
    line_height = title_font.get_linesize()
    block_height = len(lines) * line_height + gap * (len(lines) - 1)
    top = title_box.centery - block_height // 2
    for line in lines:
        area = pygame.Rect(title_box.left, top, title_box.width, line_height)
        _center_text(canvas, line, title_font, area, CREAM)
        top += line_height + gap

    _center_text(
        canvas, chapter.subtitle,
        _fit_font(chapter.subtitle, 25, subtitle_box.width, subtitle_box.height),
        subtitle_box, CREAM,
    )

    if int(elapsed * 2.5) % 2 == 0:
        prompt = "PRESS ENTER OR SPACE TO CONTINUE"
        _center_text(
            canvas, prompt,
            _fit_font(prompt, 21, prompt_box.width, prompt_box.height),
            prompt_box, CREAM,
        )

    screen.blit(pygame.transform.scale(canvas, screen.get_size()), (0, 0))
