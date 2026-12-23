# Beowulf — Level 15: Goosezilla, Final Showdown

This update targets the `dog_platformer_snapshot(20261223-215530).zip` baseline **with the previously provided sequential-level renumbering update applied**.

## Install

Copy the supplied Python files into the matching paths in the project root. Or apply `beowulf_final_boss.patch` from that same root with:

```sh
git apply --check beowulf_final_boss.patch
git apply beowulf_final_boss.patch
```

This update does **not** require new art files. It enlarges and mirrors the existing Canada-goose sprite from `Image/Sprite/Patrolling_canadian_goose.png`. American home/flee and Canada walking animations come from your existing assets.

## Design

* New `Levels/Level15.py` follows Level 14.
* The boss stands at the right, faces left, fires red/yellow laser bolts from its eye after a yellow warning beam, and has **10 HP**.
* American **homing** geese arrive periodically. Barking within the normal bark range makes them fly away from Beowulf, as in earlier levels. If their **rightward flight** intersects the giant's torso hurtbox, the giant loses **one HP** and the goose disappears. This is the only way to hurt the boss; barking directly at it does nothing.
* Canada geese march continuously **right-to-left** and leave the screen. They cannot be scared by barking. Touching a dangerous enemy or a laser invokes the existing faint/restart system.
* Platforms offer two aiming heights; one mud patch blocks an overly simple ground run.
* Defeating the boss emits `GameEvent.GAME_COMPLETE` and displays the existing `Party_Hat.JPEG` victory photo. No Goodie Sack is used in this level.

## Tuning

Constants at the top of `Entities/Boss.py`:

```python
BOSS_MAX_HEALTH = 10
BOSS_SIZE = (440, 480)
LASER_SPEED = 720.0
LASER_TELEGRAPH_TIME = 0.7
LASER_INTERVAL = 2.6
AMERICAN_INTERVAL = 3.2
CANADA_INTERVAL = 5.2
```

You can additionally tune spawn speeds/positions and the generous boss torso `hit_rect` in the same file. Fleeing American geese are currently 750 pixels/second for 2 seconds. Bark does not independently deal damage.

## Opening boss cinematic (optional, future art)

The application automatically plays an intro before Level 15 *when arriving from Level 14* if it finds:

```text
Image/Cutscenes/boss_intro_frames/frame_000.png
Image/Cutscenes/boss_intro_frames/frame_001.png
...
```

Frames must be numbered like your existing opening cutscene, and currently play at 6.5 FPS (change `_maybe_start_boss_cutscene()` in `application.py` when your animation is finalized). Enter, Space, or Escape skips directly to the boss. The intro is bypassed if the player loads directly into Level 15 from a saved checkpoint. No new cinematic artwork is required until you're ready.

## Check

From the root, with Pygame installed:

```sh
SDL_VIDEODRIVER=dummy python scripts/check_boss_level.py
python scripts/check_campaign.py
```

`check_campaign.py` expects the full **local** `Image/Intermissions` photo collection, which you omit from ZIP snapshots deliberately.

To playtest Level 15 immediately, temporarily change the starting level ID used by `Game` to `"Level15"`, or use Continue from a save with Levels 1–14 completed.

**Important:** Fainting resets the fight to 10 HP. This is intentional for the first balance pass; we can add a halfway checkpoint if ten consecutive hits prove too punitive. The new encounter's laser aim, bird-to-boss aiming, and difficulty still require interactive playtesting.
