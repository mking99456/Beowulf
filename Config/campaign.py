"""Production campaign order and chapter presentation metadata.

Level filenames remain stable so existing saves and level references continue to
work. This is the single source of truth for resume/checkpoint reconciliation.
"""

from dataclasses import dataclass


CAMPAIGN_ORDER = (
    "Level1", "Level2", "Level3", "Level7", "Level6", "Level10", "Level5",
    "Level4", "Level11", "Level8", "Level9", "Level12", "Level13", "Level14",
)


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
        "Even in his dreams, the geese find him.", "Level4",
        (25, 37, 78), (145, 204, 232),
    ),
    Chapter(
        "III", ("THE MIDNIGHT", "ESCAPE"),
        "One last trip home before sunrise.", "Level9",
        (28, 35, 54), (245, 174, 97),
    ),
)

CHAPTER_STARTS = {chapter.first_level_id: chapter for chapter in CHAPTERS}


def next_uncompleted_level(completed_levels) -> str | None:
    """First missing level in the current story sequence, or None if done.

    Used when reconciling older checkpoints after a campaign reorder.
    Completed-level IDs are never deleted or renamed.
    """
    completed = set(completed_levels)
    return next((level for level in CAMPAIGN_ORDER if level not in completed), None)


def resume_level(progress) -> str | None:
    """Resolve a pre-reorder save to the current campaign.

    Preserve every completed ID. Even a save marked game_completed=True
    under an earlier campaign can access newly added/unplayed levels.
    Only a save containing all current campaign levels is truly finished.
    """
    if progress is None:
        return None
    return next_uncompleted_level(progress.completed_levels)
