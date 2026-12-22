"""One-time artwork build step: split the large horizontal strip into PNGs.

Run from anywhere: python scripts/split_opening_cutscene.py
Requires Pillow for this build step only: python -m pip install Pillow
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Image" / "Cutscenes" / "opening_cutscene.png"
DESTINATION = ROOT / "Image" / "Cutscenes" / "opening_frames"
FRAME_WIDTH, FRAME_HEIGHT = 1280, 720


def main():
    DESTINATION.mkdir(parents=True, exist_ok=True)
    with Image.open(SOURCE) as sheet:
        if sheet.height != FRAME_HEIGHT or sheet.width % FRAME_WIDTH:
            raise ValueError(f"Unexpected cutscene strip dimensions: {sheet.size}")
        count = sheet.width // FRAME_WIDTH
        for i in range(count):
            frame = sheet.crop((i * FRAME_WIDTH, 0,
                                (i + 1) * FRAME_WIDTH, FRAME_HEIGHT))
            frame.save(DESTINATION / f"frame_{i:03d}.png")
    print(f"Exported {count} frames to {DESTINATION}")


if __name__ == "__main__":
    main()
