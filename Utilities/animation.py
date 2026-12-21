from dataclasses import dataclass, field
import pygame

@dataclass
class AnimationClip:
    frames: list[pygame.Surface]
    fps: float
    loop: bool = True
    #lock_on_last_frame: bool = False

    # Example:
    # {
    #     "head": [(207, 119), (207, 119), (207, 113)]
    # }
    attachment_points: dict[
        str,
        list[tuple[int, int]]
    ] = field(default_factory=dict)

    def __post_init__(self):
        for name, points in self.attachment_points.items():
            if len(points) != len(self.frames):
                raise ValueError(
                    f"Attachment point {name!r} has "
                    f"{len(points)} entries, but animation "
                    f"has {len(self.frames)} frames."
                )

def load_horizontal_spritesheet(
    path,
    frame_width=64,
    frame_height=64,
    frame_count=None,
):
    sheet = pygame.image.load(path).convert_alpha()

    sheet_width, sheet_height = sheet.get_size()

    if sheet_height < frame_height:
        raise ValueError(
            f"Spritesheet {path} is only {sheet_height}px high, "
            f"but frame height is {frame_height}px."
        )

    # If frame count is omitted, infer it from the sheet width.
    if frame_count is None:
        if sheet_width % frame_width != 0:
            raise ValueError(
                f"Spritesheet width {sheet_width} is not divisible "
                f"by frame width {frame_width}."
            )

        frame_count = sheet_width // frame_width

    required_width = frame_count * frame_width

    if required_width > sheet_width:
        raise ValueError(
            f"Requested {frame_count} frames of width {frame_width}, "
            f"but spritesheet is only {sheet_width}px wide."
        )

    frames = []

    for frame_index in range(frame_count):
        frame_rect = pygame.Rect(
            frame_index * frame_width,
            0,
            frame_width,
            frame_height,
        )

        frame = sheet.subsurface(frame_rect).copy()
        frames.append(frame)

    return frames

#e.g.
#walk_frames = load_horizontal_spritesheet(
#    "Assets/Beowulf/walk.png",
#    frame_width=128,
#    frame_height=96,
#    frame_count=6,
#)
#jump_frames = load_horizontal_spritesheet(
#    "Assets/Beowulf/jump.png",
#    frame_width=128,
#    frame_height=96,
#    frame_count=4,
#)

class AnimationController:
    def __init__(self):
        self.clips = {}

        self.current_name = None
        self.current_clip = None

        self.frame_index = 0
        self.frame_timer = 0.0

        self.finished = False

    def add(self, name, clip):
        self.clips[name] = clip

    def play(self, name, *, restart=False):
        if name not in self.clips:
            raise KeyError(
                f"Animation '{name}' has not been loaded. "
                f"Available animations: {list(self.clips)}"
            )

        if name == self.current_name and not restart:
            return

        self.current_name = name
        self.current_clip = self.clips[name]

        self.frame_index = 0
        self.frame_timer = 0.0
        self.finished = False

    def update(self, dt):
        if self.current_clip is None:
            return

        if self.finished:
            return

        frame_duration = 1.0 / self.current_clip.fps

        self.frame_timer += dt

        while self.frame_timer >= frame_duration:
            self.frame_timer -= frame_duration
            self.frame_index += 1

            if self.frame_index >= len(self.current_clip.frames):
                if self.current_clip.loop:
                    self.frame_index = 0
                else:
                    self.frame_index = len(
                        self.current_clip.frames
                    ) - 1

                    self.finished = True
                    break

    def get_frame(self):
        if self.current_clip is None:
            return None

        return self.current_clip.frames[
            self.frame_index
        ]
    
    def has_clip(self, name):
        return name in self.clips
    
    def get_attachment_point(self, name):
        if self.current_clip is None:
            return None

        points = self.current_clip.attachment_points.get(name)

        if points is None:
            return None

        return pygame.Vector2(
            points[self.frame_index]
        )