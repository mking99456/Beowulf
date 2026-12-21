# Config/dog_actions.py

from dataclasses import dataclass


@dataclass(frozen=True)
class ActionDefinition:
    duration: float             # seconds
    cooldown: float             # seconds
    locks_movement: bool = True
    radius_px: float = 0.0


BARK = ActionDefinition(
    duration=0.6,
    cooldown=0.3,
    locks_movement=True,
    radius_px=250.0,
)