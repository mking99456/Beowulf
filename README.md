# Beowulf production/UI update (2026-12-23)

This update is based on `dog_platformer_snapshot(20261224-013213).zip`.

Changes:
- Act chapter screens advance **only** on Enter, numpad Enter, or Space.
- Act II title: **Beowulf's Dream**.
- `Utilities/ui_font.py` centralizes the typography across code-rendered UI.
- Recommended optional typeface: Chakra Petch Regular + Bold. No font files are bundled. Download from the font authors, see WINDOWS_BUILD_README.md.
- `Application.continue_game()` uses Python module discovery so Continue works after PyInstaller bundles levels.
- Logs use per-user app-data paths on Windows (not a possibly read-only installation folder).
- `scripts/stage_release_assets.py` copies only needed runtime assets, leaving art sources untouched.
- `scripts/build_windows.ps1` builds the one-folder Windows executable using PyInstaller.
- `packaging/Beowulf.iss` is an optional Inno Setup installer recipe.
- `PRODUCTION_AUDIT.md` identifies source/unused files and Windows release caveats.

## Installation

Copy the files in this ZIP over the corresponding relative paths in your source tree, after backing up or committing the current version. Do not remove your artwork sources, intermission photos, or other project files.

Alternatively run (from project root):

```sh
git apply --check beowulf_production_prep.patch
git apply beowulf_production_prep.patch
```

The patch was checked against your uploaded baseline.

Important: the snapshot does not contain `Image/Intermissions/Party_Hat.JPEG`. Restore the actual photo from your local game before creating a Windows release.

Build guide: `WINDOWS_BUILD_README.md`.
