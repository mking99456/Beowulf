"""Production campaign order and chapter presentation metadata.

Level IDs now match story order. Legacy ID translations keep older saves
usable, while the numbered campaign sequence remains the source of truth.
"""

from dataclasses import dataclass


CAMPAIGN_ORDER = tuple(f"Level{number}" for number in range(1, 16))

# Version-1 save files used the old filenames, even though their play order
# was different. Keep this mapping forever for backwards compatibility.
LEGACY_LEVEL_ID_MAP = {
    "Level1": "Level1",
    "Level2": "Level2",
    "Level3": "Level3",
    "Level4": "Level8",   # The Moon Park
    "Level5": "Level7",   # Big World!
    "Level6": "Level5",   # Great Chicken Wing Escape
    "Level7": "Level4",   # Twin Errands
    "Level8": "Level10",  # Moon Walkway
    "Level9": "Level11",  # The Night Escape
    "Level10": "Level6",  # Great Goose Flock
    "Level11": "Level9",  # Lunar Customs
    "Level12": "Level12",
    "Level13": "Level13",
    "Level14": "Level14",
}



@dataclass(frozen=True)
class Chapter:
    number: str
    title_lines: tuple[str, ...]
    subtitle: str
    first_level_id: str
    background_color: tuple[int, int, int]
    accent_color: tuple[int, int, int]


CHAPTERS = (
    Chapter(
        "I", ("TROUBLE IN THE", "NEIGHBORHOOD"),
        "One dog. A tennis ball. Too many geese.", "Level1",
        (216, 160, 105), (84, 198, 215),
    ),
    Chapter(
        "II", ("BEOWULF'S", "MOON DREAM"),
        "Even in his dreams, the geese find him.", "Level8",
        (25, 37, 78), (145, 204, 232),
    ),
    Chapter(
        "III", ("THE MIDNIGHT", "ESCAPE"),
        "One last trip home before sunrise.", "Level11",
        (28, 35, 54), (245, 174, 97),
    ),
)

CHAPTER_STARTS = {chapter.first_level_id: chapter for chapter in CHAPTERS}


def next_uncompleted_level(completed_levels) -> str | None:
    """First missing level in the current story sequence, or None if done.

    Used when reconciling older checkpoints after migration.
    Completed-level IDs are preserved in their newly numbered form.
    """
    completed = set(completed_levels)
    return next((level for level in CAMPAIGN_ORDER if level not in completed), None)


def resume_level(progress) -> str | None:
    """Return the first unfinished stage using the current numbering.

    Version-1 saves are translated to new level IDs in save_progress.py,
    before this function is called. Completed stages remain preserved.
    """
    if progress is None:
        return None
    return next_uncompleted_level(progress.completed_levels)
