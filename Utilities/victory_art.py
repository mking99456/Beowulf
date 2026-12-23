"""Sitting Beowulf with a pixel birthday hat on the completion screen.

Uses Image/Beowulf/BeoWulfsitting.png and draws a hat at runtime, so
no new PNG artwork is required and the underlying photograph stays intact.
"""

from functools import lru_cache
from pathlib import Path

import pygame

SITTING_SHEET = (
    Path(__file__).resolve().parents[1]
    / "Image" / "Beowulf" / "BeoWulfsitting.png"
)


@lru_cache(maxsize=1)
def _birthday_mascot() -> pygame.Surface:
    sheet = pygame.image.load(SITTING_SHEET).convert_alpha()
    # Two 240x192 frames; the second is Beowulf sitting.
    sitting = sheet.subsurface(pygame.Rect(240, 0, 240, 192)).copy()
    bounds = sitting.get_bounding_rect(min_alpha=1)
    if not bounds.width or not bounds.height:
        raise ValueError("The sitting Beowulf frame has no visible pixels")
    dog = sitting.subsurface(bounds).copy()

    canvas = pygame.Surface(
        (dog.get_width() + 30, dog.get_height() + 60), pygame.SRCALPHA
    )
    dog_pos = (14, 54)
    canvas.blit(dog, dog_pos)

    # The top of the head is near (105, 125) in the original frame.
    head_x, head_y = 105, 125
    center_x = dog_pos[0] + head_x - bounds.left
    base_y = dog_pos[1] + head_y - bounds.top + 3

    pygame.draw.polygon(
        canvas, (35, 25, 26),
        [(center_x - 20, base_y + 1),
         (center_x + 20, base_y + 1),
         (center_x, base_y - 45)],
    )
    pygame.draw.polygon(
        canvas, (85, 200, 219),
        [(center_x - 16, base_y - 2),
         (center_x + 16, base_y - 2),
         (center_x, base_y - 40)],
    )
    pygame.draw.rect(canvas, (247, 174, 71), (center_x - 17, base_y - 5, 34, 7))
    pygame.draw.rect(canvas, (250, 242, 224), (center_x - 4, base_y - 47, 8, 8))
    for dx, dy in ((-7, -12), (6, -18), (-2, -28), (4, -8)):
        pygame.draw.rect(canvas, (245, 174, 97), (center_x + dx, base_y + dy, 4, 4))

    for x, y, color in (
        (8, 18, (250, 242, 224)),
        (105, 17, (85, 200, 219)),
        (117, 38, (245, 174, 97)),
        (12, 73, (245, 174, 97)),
    ):
        pygame.draw.rect(canvas, color, (x, y, 4, 4))

    return pygame.transform.scale(
        canvas, (canvas.get_width() * 2, canvas.get_height() * 2)
    )


def draw_birthday_beowulf(screen: pygame.Surface, *, banner_top: int) -> None:
    """Draw a celebratory sticker above the victory text banner."""
    mascot = _birthday_mascot()
    sw = screen.get_width()
    target_height = min(mascot.get_height(), max(50, banner_top - 35))
    if target_height < mascot.get_height():
        scale = target_height / mascot.get_height()
        mascot = pygame.transform.scale(
            mascot, (max(1, round(mascot.get_width() * scale)), target_height)
        )
    rect = mascot.get_rect(bottomright=(sw - 22, banner_top - 9))
    border = rect.inflate(12, 12)
    pygame.draw.rect(screen, (65, 36, 33), border)
    pygame.draw.rect(screen, (250, 242, 224), border, 3)
    screen.blit(mascot, rect)
