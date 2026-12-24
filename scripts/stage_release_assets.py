"""Stage only runtime image assets for a Windows/PyInstaller release.

Usage: python scripts/stage_release_assets.py

This deliberately leaves original Pixelorama/Blender sources, unused art,
archive ZIPs, raw cutscene strip, and unreferenced intermission photos in the
source tree. It does NOT delete anything.
"""

from __future__ import annotations

import argparse
import ast
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

STATIC_IMAGES = (
    "Image/Background/building_background.png",
    "Image/Background/building_background2.png",
    "Image/Background/moonlevelbackground.png",
    "Image/Beowulf/bark.png",
    "Image/Beowulf/jump3.png",
    "Image/Beowulf/walk2.png",
    "Image/Beowulf/walk_carry.png",
    "Image/Item/drumstickchickin.png",
    "Image/Item/moonlevelhelmet.png",
    "Image/Item/rock.png",
    "Image/Item/tennis_ball.png",
    "Image/Misc/SACK.png",
    "Image/Misc/sun.png",
    "Image/Screens/menuscreen.png",
    "Image/Screens/menuscreen_buttons.png",
    "Image/Screens/paused_menu.png",
    "Image/Sprite/American_Geese.png",
    "Image/Sprite/Patroling_goose.png",
    "Image/Sprite/Patrolling_canadian_goose.png",
    "Image/Sprite/bluebird.png",
    "Image/Sprite/homing_amercian_bird.png",
    "Image/Sprite/homing_goose.png",
)


def referenced_photos():
    """Read literal transition_images tuples from current level definitions."""
    photos = {"Party_Hat.JPEG"}
    for path in sorted((ROOT / "Levels").glob("Level[0-9]*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.keyword) and node.arg == "transition_images":
                try:
                    values = ast.literal_eval(node.value)
                except (ValueError, TypeError):
                    raise RuntimeError(f"Nonliteral photo references in {path}")
                for photo in values:
                    photos.add(photo)
    return sorted(photos)


def stage(output_dir: Path, *, allow_missing: bool = False):
    output_dir = output_dir.resolve()
    source_root = ROOT.resolve()
    if output_dir == source_root or source_root in output_dir.parents and output_dir.name == "Image":
        raise ValueError("Don't overwrite the source Image folder")

    required = {Path(name) for name in STATIC_IMAGES}
    required.update(Path("Image/Intermissions") / name for name in referenced_photos())

    opening_dir = ROOT / "Image" / "Cutscenes" / "opening_frames"
    required.update(p.relative_to(ROOT) for p in opening_dir.glob("frame_*.png"))

    # The pre-boss sequence is now shipped as a required part of the story.
    # Do not silently omit the entire animation if a fresh clone is missing
    # its exported frames (the old optional hook allowed this).
    boss_frames_dir = Path("Image") / "Cutscenes" / "boss_intro_frames"
    required.update(
        boss_frames_dir / f"frame_{index:03d}.png"
        for index in range(50)
    )

    missing = []
    count = 0
    size = 0
    for relative in sorted(required):
        src = ROOT / relative
        if not src.is_file():
            missing.append(str(relative))
            continue
        dest = output_dir / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        count += 1
        size += src.stat().st_size

    print(f"Staged {count} runtime images ({size / (1024*1024):.1f} MiB) into {output_dir}")
    if missing:
        print("Missing referenced assets:")
        for item in missing:
            print("  -", item)
        if not allow_missing:
            raise SystemExit(
                "Assets missing: add them before shipping a Windows release. "
                "For the boss cutscene run scripts/split_ending_cutscene.py "
                "and commit the boss_intro_frames PNGs."
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path,
        default=ROOT / "build" / "release_assets",
    )
    parser.add_argument("--allow-missing", action="store_true")
    args = parser.parse_args()
    stage(args.output, allow_missing=args.allow_missing)


if __name__ == "__main__":
    main()
