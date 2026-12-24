"""Lightweight regression checks for the Level 10/14 update.

Runs without pygame or the large art assets. For visual/collision verification,
play through Levels 10 and 14 with pygame installed.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def check_syntax():
    paths = (
        "game.py", "Levels/Level.py", "Levels/Level10.py",
        "Levels/Level14.py", "Entities/Gauntlet.py",
    )
    for name in paths:
        compile((ROOT / name).read_text(), name, "exec")


def check_level_fields():
    data = (ROOT / "Levels/Level.py").read_text()
    assert "chase_encounter: object | None = None" in data
    game = (ROOT / "game.py").read_text()
    assert "self.level.chase_encounter.update(dt, self.player, self.level)" in game
    assert game.index("self.level.chase_encounter.update(") < game.index(
        "self.level.enemies.update(dt,self.player)")

    for filename, level_id, next_id in (
        ("Levels/Level10.py", "Level10", "Level11"),
        ("Levels/Level14.py", "Level14", "Level15"),
    ):
        source = ast.parse((ROOT / filename).read_text())
        level_calls = [node for node in ast.walk(source)
                       if isinstance(node, ast.Call)
                       and isinstance(node.func, ast.Name)
                       and node.func.id == "Level"]
        assert len(level_calls) == 1
        values = {kw.arg: kw.value for kw in level_calls[0].keywords}
        assert ast.literal_eval(values["level_id"]) == level_id
        assert ast.literal_eval(values["next_level_id"]) == next_id
    moon = (ROOT / "Levels/Level10.py").read_text()
    assert "physics_overrides=MOON_PHYSICS_OVERRIDES" in moon
    assert "species=\"canada\"" in moon
    assert moon.count("HomingEnemy(") >= 3
    gauntlet = (ROOT / "Levels/Level14.py").read_text()
    assert "chase_encounter=GooseGauntlet(floor_y=floor)" in gauntlet


def check_wave_scheduler():
    # Execute the data definitions and scheduler without importing pygame;
    # substitute a dummy HomingEnemy that records the spawn arguments.
    path = ROOT / "Entities/Gauntlet.py"
    tree = ast.parse(path.read_text(), str(path))
    wanted = [node for node in tree.body
              if isinstance(node, (ast.ClassDef, ast.Assign))]
    namespace = {"__name__": "__main__", "dataclass": dataclass}

    class FakeGoose:
        def __init__(self, **kwargs):
            self.__dict__.update(kwargs)

    namespace["HomingEnemy"] = FakeGoose
    exec(compile(ast.Module(body=wanted, type_ignores=[]), str(path), "exec"), namespace)
    goose_gauntlet = namespace["GooseGauntlet"]
    waves = namespace["GAUNTLET_WAVES"]
    assert len(waves) == 4
    assert sum(len(w.chasers) for w in waves) == 8
    assert all(waves[i].trigger_x < waves[i+1].trigger_x
               for i in range(3))

    class DummyGroup(list):
        def add(self, item):
            self.append(item)

    class DummyLevel:
        enemies = DummyGroup()

    class DummyPlayer:
        def __init__(self):
            self.rect = type("Rect", (), {"centerx": 120})()

    level = DummyLevel()
    player = DummyPlayer()
    encounter = goose_gauntlet(floor_y=620)
    encounter.update(0.02, player, level)
    assert len(level.enemies) == 0
    for trigger in (1100, 2150, 3250, 4550):
        player.rect.centerx = trigger
        encounter.update(0.02, player, level)
        encounter.update(1.2, player, level)
    assert encounter.next_wave == 4
    assert len(level.enemies) == 8
    assert encounter.spawn_count == 8
    assert sum(g.species == "canada" for g in level.enemies) == 3
    assert sum(g.species == "american" for g in level.enemies) == 5
    assert all(g.position[0] >= 35.0 for g in level.enemies)
    assert all(g.detection_radius == float("inf") for g in level.enemies)
    assert min(g.speed for g in level.enemies) >= 680.0
    assert max(g.speed for g in level.enemies) >= 800.0
    # One-shot events: no extra geese if we revisit checkpoints.
    encounter.update(10.0, player, level)
    assert len(level.enemies) == 8
    # Restart creates a fresh wave controller.
    fresh = goose_gauntlet(floor_y=620)
    assert fresh.next_wave == 0 and fresh.spawn_count == 0


def main():
    check_syntax()
    check_level_fields()
    check_wave_scheduler()
    print("OK: syntax, sequential campaign links, lunar physics, pursuit waves")


if __name__ == "__main__":
    main()
