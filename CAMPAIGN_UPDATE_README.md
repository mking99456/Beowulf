# The Adventures of Beowulf — Three-act campaign update

Based on `dog_platformer_snapshot(20261223-050342).zip`.

## Installation

1. Commit or back up the current project and **back up your existing `progress.json`**. Find its path from your game's Options screen, or run:

   ```bash
   python -c 'from Utilities.save_progress import save_file_path; print(save_file_path())'
   ```

2. Extract this archive into your Beowulf project **preserving relative paths**. Copy the updated files under `Levels/`, `Entities/`, and `application.py`, plus the new `Config/campaign.py` and `Utilities/chapter_screen.py`.
3. Keep your existing image folders and the remaining game source files. This archive is **an update, not a standalone game**.
4. Run the game. Choose **New Game** for the entire new narrative order, or **Continue** to resume an existing save as described below.
5. Optional audit: `python scripts/check_campaign.py` from the project directory.

You can also apply `beowulf_campaign.patch` using `git apply --check beowulf_campaign.patch` followed by `git apply beowulf_campaign.patch`. The patch is generated for the exact uploaded snapshot; back up local changes before applying.

## What changed

### Campaign order (stable file names)

Act I — Trouble in the Neighborhood:
`Level1 → Level2 → Level3 → Level7 → Level6 → Level10 → Level5`

Act II — Beowulf's Moon Dream:
`Level4 → Level11 → Level8`

Act III — The Midnight Escape:
`Level9 → Level12 → Level13 → Level14 → GAME_COMPLETE`

The `next_level_id` in all 14 level files reflects this order. No level files have been renamed. `Config/campaign.py` defines the canonical order and chapter starting points.

### Level 10: The Great Goose Flock

- Three stationary, dangerous American geese jointly guard one chicken wing.
- A well-placed bark can scare all three at once, releasing the wing.
- The geese **become harmless immediately** upon barking; they take off with individually configured delays, speeds, and flight angles.
- A bark-immune Canada patrol guards a bridge over mud.
- A bark-immune Canada homing enemy and a final mud crossing challenge delivery to **one sack**.
- Building background 2, parallax `0.25`, offset `(80, -7)`.

New, optional `PatrolEnemy` settings: `flee_upward_bias` (default `0.25`) and `takeoff_delay` (default `0.0`). Existing levels retain their old response by default.

### Level 11: Lunar Customs: The Double Bark

- A Canada bridge patrol and crater test lunar jumps and patience.
- An American sentry guards the only tennis ball, while an American homing goose approaches. A carefully timed bark can frighten **both**.
- A final crater tests carrying and landing in low gravity.
- All lunar birds use the existing helmet overlay art and `moon` parallax settings.
- Single required item and single sack.

### Chapter cards and photos

- Opening cutscene → **Act I chapter card** → Level 1.
- Level 5 photo → **Act II chapter card** → Level 4.
- Level 8 photo → **Act III chapter card** → Level 9.
- Chapter cards show for about **3.4 seconds**; Enter or Space skips immediately.
- Every level has a Beowulf photo transition and a story-relevant caption; the final level uses its photo in the game-complete screen.
- The pixel-style chapter cards require no additional artwork. The design uses the game's tan/teal/dark palette, with nearest-neighbor scaling.

## Existing saves

The save file **is not deleted, overwritten on startup, or renamed**. On Continue, the game reads its `completed_levels` list and resumes from the **first unfinished level in the new sequence**. It preserves all completed IDs and skips already-completed levels as the updated story advances. The original saved `next_level_id` is retained on disk until the next actual completion, when the checkpoint is written normally.

Examples:
- Old save after Level 3 (old next `Level4`) resumes at **Level 7**.
- Old save after Levels 1–9 resumes at **Level 10** (the first missing level in the new order).
- A save marked `game_completed: true` from an older, shorter campaign may **Continue** into newly added levels. If all 14 current levels are complete, Continue is unavailable. No progress is deleted.

**Note:** The first-unfinished-level rule means some previously completed portions of the old narrative may now be skipped on Continue. Choose New Game to experience all three acts in the intended order.

## Playtesting checklist

1. New Game → original opening cutscene → Act I card → Level 1.
2. Complete Level 3 → Level 7 (not Level 4); Level 7 → Level 6 → Level 10.
3. Level 10: bark near the American goose flock. Check all three become harmless, fan out, and release the guarded wing. Canada birds still ignore barking. Try moving the bark origin farther back to check range.
4. Level 5 photo → Act II card → Level 4. Complete Level 4 → Level 11 → Level 8.
5. Level 11: bark when both the guardian and homing American goose are in range; check both flee, but early/late barks are less effective. Test all moon helmet overlays.
6. Level 8 photo → Act III card → Level 9 → Level 12 → Level 13 → Level 14.
7. Check every between-level Beowulf photo and story caption. Check the final photo and Game Complete state.
8. Create a temporary copy of an old save and verify Continue navigates to the intended chapter. Preserve the original save while testing.

## Validation limits

All 14 level constructors and their object references were checked with a lightweight Pygame substitute; the Python code compiles, all transition-photo filenames were verified against the uploaded archive, and the full `next_level_id` chain is complete. Full interactive gameplay and difficulty remain to be playtested on a local Pygame installation.
