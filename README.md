# American goose guardians and bluebird placeholders

This update adds a dangerous, stationary American goose guardian using
`Image/Sprite/American_Geese.png` panels 1–3 (standing) and panels 4–9 (flying).
The goose causes fainting on touch until Beowulf barks within the existing
bark radius, at which point it becomes harmless, takes off, and flies away.

The safe item guardians use a dedicated `Bluebird` class, currently rendered
as the same blue-circle placeholder until the bluebird art is available.

## Installation

The ZIP includes replacement files at their project-relative paths:

* `Entities/Enemy.py` — adds standing-art loader and `AmericanGooseGuardian`.
* `Entities/Bird.py` — adds `Bluebird` (harmless by construction).
* `Levels/Level2.py` — friendly bluebird.
* `Levels/Level6.py` — dangerous goose guarding chicken wing.
* `Levels/Level7.py` — bluebird on left, dangerous goose on right.
* `Levels/Level8.py` — friendly bluebird guarding tennis ball.
* `Levels/Level9.py` — dangerous goose guarding chicken wing.

**Important:** `Entities/Enemy.py` in this bundle includes the American-goose
flying-animation update from the previous conversation. It also preserves the
90-degree helmet rotation and your current helmet constants. If you have made
additional local modifications to these files, review the diff before
replacing them.

Use either the complete files, **or** the included patch, not both.
The patch assumes that the earlier flying animation update is already
installed, and the level files match snapshot `20261222-211455`:

    patch -p1 --dry-run < american_goose_guardians.patch
    patch -p1 < american_goose_guardians.patch

No `game.py` changes: `AmericanGooseGuardian` is added to `level.creatures`,
where your existing bark, dangerous-collision, and item-guard checks already
operate. The existing `Level.enemies` group retains patrollers and homing geese.

## How to use a guardian in another level

    wing = object_factory.make_chicken_wing(
        name="Prize Wing", position=(600, ground_y - 65),
    )
    collectibles.add(wing)
    creatures.add(
        AmericanGooseGuardian(
            name="Goose Guard", position=(640, ground_y - 42),
            guarded_item=wing, facing_direction=-1,
        )
    )

Goose `position` still uses the original 42×42 logical body's top-left,
with the visible 100×106 goose anchored by its feet.

## Validation

Python syntax checked for all seven modified modules. Confirmed the patch
applies to the previous animated Enemy.py and the latest snapshot level files.
Pygame is unavailable in this environment, so in-game visuals and level
balance have not been interactively tested.
