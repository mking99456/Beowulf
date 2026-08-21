from pathlib import Path

from Utilities.animation import (
    AnimationClip,
    load_horizontal_spritesheet,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DOG_SPRITE_DIR = (
    PROJECT_ROOT
    / "Image"
    / "Beowulf"
)

FRAME_WIDTH = 64
FRAME_HEIGHT = 64


def load_dog_animations():
    """
    Load all currently available Beowulf animation clips.

    Frame counts are inferred from spritesheet widths.
    """

    walk_frames = load_horizontal_spritesheet(
        DOG_SPRITE_DIR / "walk.png",
        frame_width=FRAME_WIDTH,
        frame_height=FRAME_HEIGHT,
    )

    jump_frames = load_horizontal_spritesheet(
        DOG_SPRITE_DIR / "jump.png",
        frame_width=FRAME_WIDTH,
        frame_height=FRAME_HEIGHT,
    )

    return {
        "walk": AnimationClip(
            frames=walk_frames,
            fps=10.0,
            loop=True,
        ),

        "jump": AnimationClip(
            frames=jump_frames,
            fps=8.0,
            loop=False,
        ),
    }