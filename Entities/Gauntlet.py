"""Event-driven pursuit waves for Level 14: The Goose Gauntlet.

No new goose physics or bark mechanics are defined here. When Beowulf
passes each checkpoint, the encounter spawns ordinary HomingEnemy geese
behind him. Waves are finite and deterministic, and reset with the level.
"""

from dataclasses import dataclass

from Entities.Enemy import HomingEnemy


@dataclass(frozen=True)
class Chaser:
    """One pursuer: delay (s), species, trailing distance, altitude, speed."""

    delay: float
    species: str
    behind_px: float
    height_above_floor: float
    speed: float


@dataclass(frozen=True)
class ChaseWave:
    trigger_x: float
    chasers: tuple[Chaser, ...]


# All speeds and distances are in world pixels / seconds / pixels.
# Earlier waves teach the pursuit, later waves layer American geese that
# can be barked away with Canada geese that must be physically evaded.
GAUNTLET_WAVES = (
    ChaseWave(1050, (
        Chaser(0.0, "american", 410, 195, 685),
    )),
    ChaseWave(2050, (
        Chaser(0.0, "canada",   530, 140, 755),
        Chaser(0.85, "american", 655, 310, 700),
    )),
    ChaseWave(3200, (
        Chaser(0.0, "american", 420, 195, 745),
        Chaser(0.65, "american", 660, 340, 715),
        Chaser(1.15, "canada",   820, 120, 790),
    )),
    ChaseWave(4450, (
        Chaser(0.0, "canada",   530, 175, 815),
        Chaser(0.65, "american", 720, 305, 760),
    )),
)


class GooseGauntlet:
    """Spawn new pursuers behind the player at four progress checkpoints."""

    def __init__(self, *, floor_y, waves=GAUNTLET_WAVES):
        self.floor_y = float(floor_y)
        self.waves = tuple(waves)
        self.next_wave = 0
        self.pending = []  # [remaining_seconds, Chaser]
        self.spawn_count = 0

    def update(self, dt, player, level):
        dt = max(0.0, float(dt))
        player_x = float(player.rect.centerx)

        # Activate a wave exactly once. Crossing several trigger lines
        # in a long frame still creates each corresponding wave.
        while (self.next_wave < len(self.waves)
               and player_x >= self.waves[self.next_wave].trigger_x):
            wave = self.waves[self.next_wave]
            self.pending.extend([spec.delay, spec] for spec in wave.chasers)
            self.next_wave += 1

        still_pending = []
        for remaining, spec in self.pending:
            remaining -= dt
            if remaining <= 0.0:
                self._spawn(level, player_x, spec)
            else:
                still_pending.append([remaining, spec])
        self.pending = still_pending

    def _spawn(self, level, player_x, spec):
        self.spawn_count += 1
        # Clamping avoids invalid negative world coordinates. By spawning
        # several hundred pixels BEHIND the player, the chase builds up
        # instead of causing unavoidable contact at the activation point.
        x = max(35.0, player_x - spec.behind_px)
        y = self.floor_y - 42.0 - spec.height_above_floor
        level.enemies.add(HomingEnemy(
            name=f"Gauntlet {spec.species.title()} Pursuer {self.spawn_count}",
            species=spec.species,
            position=(x, y),
            speed=spec.speed,
            detection_radius=float("inf"),
            flee_speed=610.0,
            flee_duration=1.5,
        ))
