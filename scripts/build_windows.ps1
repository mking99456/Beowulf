# Run this on a Windows machine from the project directory.
# Builds an unpacked application folder: dist\Beowulf\Beowulf.exe
$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path (Join-Path $PSScriptRoot '..'))

python -m pip install -r requirements.txt
python -m pip install pyinstaller

# Fails if a needed photo (including the real birthday-hat photograph) is missing.
python scripts/stage_release_assets.py
if ($LASTEXITCODE -ne 0) { throw 'Missing runtime images; correct them before building.' }

$addData = @( '--add-data', 'build\release_assets\Image;Image' )

# If the font was installed locally, include it in the final executable.
if ((Test-Path 'Fonts\ChakraPetch-Regular.ttf')) {
    $addData += @( '--add-data', 'Fonts;Fonts' )
}

python -m PyInstaller --noconfirm --clean --onedir --windowed `
    --name Beowulf --collect-submodules Levels @addData main.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller build failed.' }

Write-Host 'Built dist\Beowulf\Beowulf.exe'
Write-Host 'Ship the entire dist\Beowulf directory, not the exe alone.'
