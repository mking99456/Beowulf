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
        DOG_SPRITE_DIR / "walk2.png",
        frame_width=240,
        frame_height=192,
    )

    jump_frames = load_horizontal_spritesheet(
        DOG_SPRITE_DIR / "jump2.png",
        frame_width=240,
        frame_height=152,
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