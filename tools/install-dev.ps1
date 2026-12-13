# Developer install: copies the extension into Inkscape's user extensions folder.
# Installs nothing if Inkscape is not found.
#
#   tools\install-dev.cmd

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'inkscape-common.ps1')

$python = Find-InkscapePython
if (-not $python) {
    Write-Host 'Inkscape was not found, so nothing was installed. Install Inkscape from https://inkscape.org first.' -ForegroundColor Red
    exit 1
}
Write-Host "Inkscape found: $(Split-Path (Split-Path $python -Parent) -Parent)" -ForegroundColor DarkGray

$repoRoot = Split-Path $PSScriptRoot -Parent
$target = Join-Path $env:APPDATA 'inkscape\extensions\kroy'
New-Item -ItemType Directory -Force -Path $target | Out-Null

Get-ChildItem (Join-Path $repoRoot 'extension') -File |
    Where-Object { $_.Extension -in '.inx', '.py' } |
    ForEach-Object { Copy-Item $_.FullName $target -Force }

$engineTarget = Join-Path $target 'cutter_engine'
if (Test-Path -LiteralPath $engineTarget) { Remove-Item -LiteralPath $engineTarget -Recurse -Force }
New-Item -ItemType Directory -Force -Path $engineTarget | Out-Null
Get-ChildItem (Join-Path $repoRoot 'cutter_engine') -Filter '*.py' |
    ForEach-Object { Copy-Item $_.FullName $engineTarget -Force }

Write-Host "Installed to $target" -ForegroundColor Green
Write-Host 'Restart Inkscape, then use Extensions > Kroy > Send to Cutter...'
