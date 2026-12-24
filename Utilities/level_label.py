"""Compact pixel-style stage label for gameplay and the pause menu."""

from functools import lru_cache

import pygame

from Config.campaign import CAMPAIGN_ORDER
from Utilities.ui_font import ui_font

INK = (26, 24, 28)
BROWN = (105, 57, 47)
CYAN = (85, 200, 219)
CREAM = (250, 242, 224)


@lru_cache(maxsize=48)
def _label_image(level_id: str, display_name: str) -> pygame.Surface:
    """Render once per level rather than allocating fonts and surfaces every frame."""
    try:
        stage_number = CAMPAIGN_ORDER.index(level_id) + 1
        number_text = f"STAGE {stage_number:02d}/{len(CAMPAIGN_ORDER):02d}"
    except ValueError:
        number_text = level_id.upper()  # Also supports development-only levels.

    number_font = ui_font(22, bold=True)
    name_font = ui_font(25, bold=True)
    number = number_font.render(number_text, False, CYAN)
    name = name_font.render(display_name, False, CREAM)
    width = max(number.get_width(), name.get_width()) + 24
    height = 73
    label = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(label, BROWN, (0, 0, width, height))
    pygame.draw.rect(label, CREAM, (3, 3, width - 6, height - 6), 2)
    pygame.draw.rect(label, INK, (7, 7, width - 14, height - 14))
    label.blit(number, (12, 7))
    label.blit(name, (12, 36))
    return label


def draw_level_label(
    screen: pygame.Surface,
    level_id: str,
    display_name: str,
) -> None:
    """Draw over gameplay briefly or over the pause menu indefinitely."""
    label = _label_image(level_id, display_name)
    margin = max(8, round(screen.get_width() * 0.012))
    if label.get_width() > screen.get_width() - 2 * margin:
        ratio = max(0.1, (screen.get_width() - 2 * margin) / label.get_width())
        label = pygame.transform.scale(
            label, (max(1, round(label.get_width() * ratio)),
                    max(1, round(label.get_height() * ratio)))
        )
    screen.blit(label, (margin, margin))
