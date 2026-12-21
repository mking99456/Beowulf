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

WALK_HEAD_POINTS = [
    (207, 119),
    (207, 119),
    (207, 113),
]

JUMP_HEAD_POINTS = [
    (196, 87),
    (196, 87),
    (214, 69),
    (214, 28),
    (219, 11),
    (220, 23),
    (225, 28),
    (208, 52),
    (202, 63),
    (202, 69),
]

BARK_HEAD_POINTS = [
    (207, 23),
    (209, 23),
    (207, 23),
    (207, 23),
    (207, 23),
    (207, 23),
    (209, 23),
    (207, 23),
    (207, 23),
    (207, 23),
]

# ---------------------------------------------------------
# Mouth attachment points
# ---------------------------------------------------------

# walk2.png: 3 frames, 240 x 192 each
WALK_MOUTH_POINTS = [
    (216, 135),
    (216, 135),
    (214, 135),
]

# walk_carry.png: 3 frames, 240 x 192 each
WALK_CARRY_MOUTH_POINTS = [
    (216, 137),
    (216, 136),
    (216, 131),
]

# jump3.png: 10 frames, 240 x 152 each
JUMP_MOUTH_POINTS = [
    (206, 95),
    (206, 95),
    (222, 76),
    (224, 39),
    (231, 19),
    (231, 31),
    (234, 44),
    (219, 67),
    (210, 81),
    (201, 88),
]

# bark.png: 10 frames, 240 x 96 each
BARK_MOUTH_POINTS = [
    (217, 34),
    (223, 43),
    (217, 34),
    (217, 34),
    (217, 34),
    (223, 43),
    (217, 34),
    (217, 34),
    (217, 34),
    (217, 34),
]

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
        DOG_SPRITE_DIR / "jump3.png",
        frame_width=240,
        frame_height=152,
    )

    bark_frames = load_horizontal_spritesheet(
        DOG_SPRITE_DIR / "bark.png",
        frame_width = 240,
        frame_height = 96,
    )

    carry_frames = load_horizontal_spritesheet(
        DOG_SPRITE_DIR / "walk_carry.png",
        frame_width=240,
        frame_height=192,
    )

    return {
        "walk": AnimationClip(
            frames=walk_frames,
            fps=10.0,
            loop=True,
            attachment_points={
                "head": WALK_HEAD_POINTS,
                "mouth": WALK_MOUTH_POINTS,
            },
        ),

        "walk_carry": AnimationClip(
            frames=carry_frames,
            fps=10.0,
            loop=True,
            attachment_points={
                "head": WALK_HEAD_POINTS,
                "mouth": WALK_CARRY_MOUTH_POINTS,
            },
        ),

        "jump": AnimationClip(
            frames=jump_frames,
            fps=8.0,
            loop=False,
            attachment_points={
                "head": JUMP_HEAD_POINTS,
                "mouth": JUMP_MOUTH_POINTS,
            },
        ),

        "bark": AnimationClip(
            frames = bark_frames,
            fps=8.0,
            loop=False,
            attachment_points={
                "head": BARK_HEAD_POINTS,
                "mouth": BARK_MOUTH_POINTS,
            },
        )
    }