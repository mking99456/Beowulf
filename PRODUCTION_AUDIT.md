# Beowulf: production-readiness and unused-file audit

Based on `dog_platformer_snapshot(20261224-013213).zip`, with a source-level reference scan. **Nothing was deleted.** The release staging script excludes files that are not needed at runtime.

## User-facing changes

- Chapter screens no longer time out. Enter, numpad Enter, or Space advances the act card.
- Act II is **BEOWULF'S DREAM**. The moon-themed subtitle remains.
- The in-code text UI uses `Utilities/ui_font.py`, with recommended **Chakra Petch**. See `WINDOWS_BUILD_README.md` to set up the optional Regular and Bold font assets. No font binaries are included in this update.
- Source spritesheet menus (`Image/Screens/menuscreen*.png`, `paused_menu.png`) have lettering baked into their artwork. To make **those** labels match the new typeface, edit and re-export the original Pixelorama artwork separately.

## Clearly exclude from Windows production bundle

These are source artifacts, not runtime dependencies:

- `Entities/Blender_Files/`, `Entities/Pixelorama_Files/`, `Image/The_BayWolf_game/`
- All `*.pxo`, `*.blend`, `*.blend1` Pixelorama/Blender source files. Keep them under version control or in an art-source archive.
- `Image/Cutscenes/opening_cutscene.png`: the large *source strip*. The game actually loads `Image/Cutscenes/opening_frames/frame_*.png`. Keep the source elsewhere for future edits; keep all **130 frames** in the Windows release.
- Older backup archives / patch bundles: `dog_platformer_snapshot_v2.zip`, `beowulf_final_boss_update/`, `beowulf_boss_spawn_tuning/`, `boss_burst_tuning.patch`.
- `requirements_old.txt`, `example.py`, `logs/`, `__pycache__/`, `scripts/` (diagnostic/build tools, not runtime), and old project-root duplicate `item_assets.py`.
- `Image/Background/menuscreen.png` (old copy), `Image/Background/menuscreen.pxo` (source), `Image/Screens/menuscreen.pxo` (source).
- `Image/Background/Bonnie.png` and both `Image/Background/Great_Salt_Lake.png` and `Image/Misc/Great_Salt_Lake.png` (currently unreferenced in the runtime code).
- `Image/Sprite/Hummingbird_Bird_Vintage_Art.png`, `Hummingbird_small.png`, `bird.png`, `bird_small.png` (current Bluebird uses `bluebird.png`).
- Legacy image sprites `Image/Beowulf/walk.png`, `jump.png`, `jump2.png`. Current animation references `walk2.png`, `jump3.png`, `bark.png`, `walk_carry.png`.
- `Image/Beowulf/BeoWulfsitting.png` is only referenced by the obsolete `Utilities/victory_art.py`. The **current** victory screen instead uses the real `Image/Intermissions/Party_Hat.JPEG` (not included in this upload).

The `scripts/stage_release_assets.py` helper stages only the known gameplay images, cutscene frames, and images actually named by `transition_images` in levels. Current source snapshot contains **165 of 166** expected runtime image files. The missing asset is **`Image/Intermissions/Party_Hat.JPEG`**. There are **43 other image files (about 42.7 MiB)** not included in the proposed runtime set. This is an *exclusion from the release*, **not** an instruction to erase photos from the project.

### Important caution with photos

The `Image/Intermissions` folder contains many photographs not currently referenced in the 15 level definitions. Most are intentionally omitted from the user's test snapshots. Do not permanently delete them; only exclude unused ones from the *shipping bundle*. Newly added transitions must be re-staged in a future build.

## Source-code files requiring caution before deletion

- `Utilities/victory_art.py` is currently unimported, and its pixel-hat illustration is superseded by `Party_Hat.JPEG`. It can be archived, then deleted after verifying the Windows build.
- `Utilities/player_coordinates.py` is a debug utility, not presently imported by the gameplay path. It is not bundled by PyInstaller unless referenced.
- `Levels/Level0.py` appears to be an old test level; the shipped campaign uses `Level1` through `Level15`. Do not remove until confirming it isn't needed for your own debugging tools.
- `Entities/Beowulf.py` appears to be legacy code; the current player is created through `Entities/player_factory.py` and `Entities/Dog.py`. Archive, then remove only after search/testing.
- The root `README.md` describes an older guardian update, and no longer describes the complete game. It should be replaced with a proper project README later; keep it for historical notes for now.
- `Image/Background/menuscreen.png` is distinct from the active `Image/Screens/menuscreen.png` asset.

### Do not remove

- `Image/Cutscenes/opening_frames/` (opening movie depends on it).
- `Image/Screens/*.png` (title, main menu, pause menu).
- `Image/Intermissions/Party_Hat.JPEG` once supplied (victory photo).
- `Config`, `Entities`, `Levels`, `Utilities`, `main.py`, `application.py`, `game.py`, `update.py`, `input.py`.
- `Utilities/save_progress.py` and its user-data save path; existing Windows saves are preserved by the installer.

## Windows packaging audit

- `Levels.level_loader.load_level()` imports levels dynamically; the Windows build command includes `--collect-submodules Levels` to avoid missing modules.
- Previously `Application.continue_game()` required a physical `Levels/LevelN.py` file. This has been replaced with an `importlib.util.find_spec()` check, compatible with PyInstaller's bundled modules.
- `configure_logging()` now writes to a user-writable platform folder rather than a relative `logs/` under a possibly read-only installation directory.
- Existing save files live under `%APPDATA%\TheAdventuresOfBeowulf\progress.json` on Windows.
- Test `Image/Intermissions/Party_Hat.JPEG` on Windows. The present snapshot omitted it; release staging fails without it unless `--allow-missing` is deliberately passed.
- An installer requires a Windows build (PyInstaller cannot produce a native Windows `.exe` from Linux). An optional Inno Setup project is included.

## Recommended next checks

1. Play a new game and verify Act I does not advance until Enter/Space; repeat for Act II/III.
2. Install both recommended font files locally and inspect text fit in Options, stage labels and Act II. The default font is used until they are installed.
3. Test Continue from a real Windows save, opening cutscene playback, pause controls, and the real birthday photo after Level 15.
4. Build on Windows using `scripts/build_windows.ps1`, then test on a clean Windows PC without Python installed.
5. Package with Inno Setup after successfully testing `dist/Beowulf/Beowulf.exe`.
