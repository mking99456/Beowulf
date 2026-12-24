"""Export the 50-frame pre-boss animation as standalone PNG images.

Source: Image/Cutscenes/ending_cutscene.png (horizontal 1280x720 strip).
Output: Image/Cutscenes/boss_intro_frames/frame_000.png, ...

Run from the repository root with:
    python -m pip install Pillow
    python scripts/split_ending_cutscene.py

Pillow is only needed to regenerate frames; the game plays PNGs using pygame.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Image" / "Cutscenes" / "ending_cutscene.png"
DESTINATION = ROOT / "Image" / "Cutscenes" / "boss_intro_frames"
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
EXPECTED_FRAMES = 50


def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Missing pre-boss artwork: {SOURCE}")

    with Image.open(SOURCE) as sheet:
        if sheet.size != (EXPECTED_FRAMES * FRAME_WIDTH, FRAME_HEIGHT):
            raise ValueError(
                f"Unexpected ending_cutscene.png size {sheet.size}. "
                f"Expected {(EXPECTED_FRAMES * FRAME_WIDTH, FRAME_HEIGHT)} "
                f"for {EXPECTED_FRAMES} frames."
            )

        DESTINATION.mkdir(parents=True, exist_ok=True)
        for index in range(EXPECTED_FRAMES):
            frame = sheet.crop((
                index * FRAME_WIDTH, 0,
                (index + 1) * FRAME_WIDTH, FRAME_HEIGHT,
            ))
            frame.save(DESTINATION / f"frame_{index:03d}.png", optimize=True)

    print(f"Exported {EXPECTED_FRAMES} frames to {DESTINATION}")


if __name__ == "__main__":
    main()
