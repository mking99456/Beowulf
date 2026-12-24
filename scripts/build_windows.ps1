# Build on Windows from a fresh, updated Git clone.
# Use a Python 3.12 virtual environment (see WINDOWS_BUILD_README.md).
$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..'))

if (-not (Test-Path 'Fonts\ChakraPetch-Regular.ttf') -or
    -not (Test-Path 'Fonts\ChakraPetch-Bold.ttf')) {
    throw 'Both Chakra Petch TTFs must be present under Fonts\. Add them before building to prevent silent font fallback.'
}
if (-not (Test-Path 'Fonts\OFL.txt')) {
    Write-Warning 'Chakra Petch OFL.txt is missing. Obtain the official SIL OFL notice and include it before distributing the build.'
}

python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Could not install game dependencies.' }
python -m pip install pyinstaller
if ($LASTEXITCODE -ne 0) { throw 'Could not install PyInstaller.' }

# Fails early if any referenced image or intermission photo is missing.
python scripts/stage_release_assets.py
if ($LASTEXITCODE -ne 0) { throw 'Missing runtime images. Check the list above.' }

# Relative data paths match all existing Path(__file__) asset lookups.
python -m PyInstaller --noconfirm --clean --onedir --windowed `
    --name Beowulf `
    --collect-submodules Levels `
    --add-data 'build\release_assets\Image;Image' `
    --add-data 'Fonts;Fonts' `
    main.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller build failed.' }

Write-Host 'Built dist\Beowulf\Beowulf.exe'
Write-Host 'Run the EXE from this folder, then distribute the ENTIRE dist\Beowulf directory.'
