"""Low-memory sequential playback of PNG cutscene frames."""

from pathlib import Path
import pygame

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OPENING_FRAMES = PROJECT_ROOT / "Image" / "Cutscenes" / "opening_frames"


class CutscenePlayer:
    def __init__(self, frames_dir=OPENING_FRAMES, fps=6.5):
        self.paths = sorted(Path(frames_dir).glob("frame_*.png"))
        if not self.paths:
            raise FileNotFoundError(
                f"No cutscene frames in {frames_dir}. "
                "Run scripts/split_opening_cutscene.py first."
            )
        if fps <= 0:
            raise ValueError("Cutscene FPS must be positive")
        self.fps = float(fps)
        self.elapsed = 0.0
        self.index = 0
        self._loaded_index = -1
        self._image = None

    def update(self, dt: float) -> bool:
        """Advance playback. Return True after the last frame's allotted time."""
        self.elapsed += max(0.0, dt)
        if self.elapsed >= len(self.paths) / self.fps:
            return True
        self.index = min(int(self.elapsed * self.fps), len(self.paths) - 1)
        return False

    def draw(self, screen: pygame.Surface) -> None:
        if self._loaded_index != self.index:
            self._image = pygame.image.load(self.paths[self.index]).convert_alpha()
            self._loaded_index = self.index

        screen.fill("black")
        frame = self._image
        if frame.get_size() != screen.get_size():
            w, h = frame.get_size()
            sw, sh = screen.get_size()
            scale = min(sw / w, sh / h)
            frame = pygame.transform.smoothscale(
                frame, (round(w * scale), round(h * scale))
            )
        screen.blit(frame, frame.get_rect(center=screen.get_rect().center))
        pygame.display.flip()
