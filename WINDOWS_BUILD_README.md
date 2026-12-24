# Build Beowulf for Windows (preliminary distribution)

This project uses Python and Pygame. The simplest reliable first Windows build is a **PyInstaller one-folder application**, followed optionally by an Inno Setup installer.

## 1. Typography

Recommended font: **Chakra Petch**, Regular + Bold (SIL Open Font License 1.1). It has a squared, mildly futuristic / game-like feel, while staying legible in larger bodies of UI text.

Obtain the `.ttf` font files directly from their official public source:

- https://github.com/google/fonts/tree/main/ofl/chakrapetch

Place your own copies at:

```
Fonts/ChakraPetch-Regular.ttf
Fonts/ChakraPetch-Bold.ttf
```

Also read and preserve the font's SIL OFL license notice when you distribute the finished game. **No font files are included with this code update.** Without the optional TTF files, all in-code UI text consistently uses Pygame's included default font, on both Linux and Windows.

The sprite-based title/main/pause menus contain text drawn directly into PNGs, so their typography cannot be changed simply by switching a Python font.

## 2. Prepare on your Windows PC

Install a Windows build of Python (3.12 is a conservative choice for Pygame compatibility), ensure `python` works in PowerShell, and install the code from this update over your current game tree.

Ensure the following source assets exist:

```
Image/Intermissions/Party_Hat.JPEG
Image/Cutscenes/opening_frames/frame_000.png  (and remaining frames)
```

The birthday-hat photo is absent from the current uploaded ZIP, so **add it from your full local project before building**.

Open PowerShell in the project folder and run:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_windows.ps1
```

The script installs `requirements.txt` and PyInstaller, stages only runtime images (not art project sources), and builds:

```
dist/Beowulf/Beowulf.exe
```

**Run and distribute the whole `dist/Beowulf` folder**, not just `Beowulf.exe`. It should run on Windows without a separate Python installation.

## 3. Optional installer

Install [Inno Setup](https://jrsoftware.org/isinfo.php), then compile `packaging/Beowulf.iss`. It creates `Beowulf-Setup-0.1.0.exe` in `dist/installer/`, installing to the user's local AppData program folder and adding a Start Menu shortcut. Check the installer and uninstall behavior on a clean Windows machine.

## 4. Where user data goes

- Save: `%APPDATA%\TheAdventuresOfBeowulf\progress.json`
- Logs: `%LOCALAPPDATA%\TheAdventuresOfBeowulf\logs\beowulf.log`

Neither should live inside the installed application folder, so updates and uninstall won't unexpectedly erase the user's save.

## 5. Validation limits

This update has been syntax checked and audited against source-file references. A native Windows executable or installer has **not** been built here. All Windows/Pygame behavior still needs testing on your own machine. The source-file asset staging check currently reports a missing `Party_Hat.JPEG` in the uploaded snapshot.
