# Goosezilla American goose spawn tuning

Only `Entities/Boss.py` changes. Copy `Entities/Boss.py` over your existing file, or apply `boss_spawn_tuning.patch` from your game root using `git apply --check boss_spawn_tuning.patch && git apply boss_spawn_tuning.patch`.

The boss is left-facing and stands at x=1760..2200 in Level15. American geese now spawn at boss.right + 80 (x=2280 at the current boss size) and initially appear just beyond the right edge of the arena. Their detection radius is infinity, so they pursue Beowulf regardless of distance. Once they come left of the boss, a bark that sends them rightward can still damage it. The 3-American cap, spawn intervals, lasers, Canada walkers, and HP remain unchanged.

The American goose sprite may initially extend beyond the declared 2300-pixel world width; this is intentional for an offscreen entrance. The homing enemy does not use world-boundary collision checks.
