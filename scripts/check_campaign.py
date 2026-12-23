"""Check story links and photo references without importing Pygame."""

from __future__ import annotations

import ast
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Config.campaign import CAMPAIGN_ORDER, CHAPTER_STARTS  # noqa: E402


def level_kwargs(level_id):
    source = ast.parse((ROOT / "Levels" / f"{level_id}.py").read_text())
    calls = [node for node in ast.walk(source)
             if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Name)
             and node.func.id == "Level"]
    if len(calls) != 1:
        raise AssertionError(f"{level_id}: expected exactly one Level() call")
    return {kw.arg: kw.value for kw in calls[0].keywords}


def main():
    assert CAMPAIGN_ORDER == tuple(f"Level{i}" for i in range(1, 16))
    for index, level_id in enumerate(CAMPAIGN_ORDER):
        kw = level_kwargs(level_id)
        expected_next = (CAMPAIGN_ORDER[index + 1]
                         if index + 1 < len(CAMPAIGN_ORDER) else None)
        actual_id = ast.literal_eval(kw["level_id"])
        assert actual_id == level_id, (level_id, actual_id)
        actual_next = ast.literal_eval(kw["next_level_id"])
        assert actual_next == expected_next, (level_id, actual_next, expected_next)
        photos = ast.literal_eval(kw["transition_images"])
        assert photos, f"{level_id}: no transition photos"
        for name in photos:
            assert (ROOT / "Image" / "Intermissions" / name).is_file(), (level_id, name)
        caption = ast.literal_eval(kw["transition_caption"])
        assert caption.strip(), f"{level_id}: no caption"
        print(f"{level_id} -> {actual_next or 'Complete'}: {len(photos)} photo(s)")
    assert set(CHAPTER_STARTS) == {"Level1", "Level8", "Level11"}
    print("Campaign chain, chapter starts, captions and photographs: OK")


if __name__ == "__main__":
    main()
