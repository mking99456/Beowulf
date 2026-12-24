"""Single font choice for Beowulf's text-based UI.

Chakra Petch is recommended for its readable, squared, retro-friendly forms.
Place regular and bold TTFs in project/Fonts/ to enable it.  If the files
are absent, use Pygame's packaged default rather than a platform-dependent
system font.  No font files are distributed with this code update.
"""

from functools import lru_cache
from pathlib import Path

import pygame

FONT_DIR = Path(__file__).resolve().parents[1] / "Fonts"
REGULAR = FONT_DIR / "ChakraPetch-Regular.ttf"
BOLD = FONT_DIR / "ChakraPetch-Bold.ttf"


@lru_cache(maxsize=64)
def ui_font(size: int, *, bold: bool = False) -> pygame.font.Font:
    if size < 1:
        raise ValueError("Font size must be positive")
    path = BOLD if bold else REGULAR
    if path.is_file():
        return pygame.font.Font(str(path), size)
    if bold and REGULAR.is_file():
        font = pygame.font.Font(str(REGULAR), size)
        font.set_bold(True)
        return font
    # Bundled with Pygame, independent of fonts installed on Windows.
    font = pygame.font.Font(None, size)
    if bold:
        font.set_bold(True)
    return font
