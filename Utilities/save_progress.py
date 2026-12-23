"""Small, atomic between-level save files for The Adventures of Beowulf."""

from dataclasses import dataclass
from pathlib import Path
import json
import logging
import os
import re
import sys
import tempfile

from Config.campaign import LEGACY_LEVEL_ID_MAP

logger = logging.getLogger(__name__)
SAVE_VERSION = 2
_LEVEL_ID = re.compile(r"Level[1-9][0-9]*\Z")


@dataclass(frozen=True)
class SavedProgress:
    next_level_id: str | None
    completed_levels: tuple[str, ...] = ()
    game_completed: bool = False


def save_file_path() -> Path:
    """Keep writable user data outside the installed game directory."""
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return base / "TheAdventuresOfBeowulf" / "progress.json"


def load_progress() -> SavedProgress | None:
    path = save_file_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Save file must contain a JSON object")
        stored_version = data.get("version")
        if stored_version not in (1, SAVE_VERSION):
            raise ValueError("Unsupported save-file version")
        completed = data.get("completed_levels", [])
        next_id = data.get("next_level_id")
        finished = data.get("game_completed", False)
        if not isinstance(completed, list) or not all(
            isinstance(level, str) and _LEVEL_ID.fullmatch(level)
            for level in completed
        ):
            raise ValueError("Invalid completed_levels")
        if next_id is not None and (
            not isinstance(next_id, str) or not _LEVEL_ID.fullmatch(next_id)
        ):
            raise ValueError("Invalid next_level_id")
        if not isinstance(finished, bool) or (not finished and next_id is None):
            raise ValueError("Invalid save progress")
        if stored_version == 1:
            # The previous campaign used nonsequential level IDs. A saved
            # "Level4", for example, means the old Moon level, now Level8.
            # Translate on read, without modifying progress.json on disk.
            next_id = LEGACY_LEVEL_ID_MAP.get(next_id) if next_id else None
            completed = [LEGACY_LEVEL_ID_MAP.get(level, level)
                         for level in completed]
            logger.info("Loaded v1 progress using legacy level-ID mapping")
        return SavedProgress(
            next_level_id=next_id,
            completed_levels=tuple(completed),
            game_completed=finished,
        )
    except FileNotFoundError:
        return None
    except (OSError, json.JSONDecodeError, ValueError, TypeError) as exc:
        logger.warning("Could not read save file %s: %s", path, exc)
        return None


def save_progress(progress: SavedProgress) -> None:
    """Atomically replace the save so a crash cannot leave a partial JSON file."""
    path = save_file_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": SAVE_VERSION,
        "next_level_id": progress.next_level_id,
        "completed_levels": sorted(set(progress.completed_levels)),
        "game_completed": progress.game_completed,
    }
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=".progress-", suffix=".tmp", delete=False,
        ) as handle:
            temporary_path = Path(handle.name)
            json.dump(payload, handle, indent=2)
            handle.write("\n")
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
