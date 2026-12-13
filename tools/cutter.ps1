# Runs the cutter engine command-line tool with Inkscape's own Python.
# Finds Inkscape on any drive (registry first, then Program Files on every
# drive). If Inkscape is not found, falls back to another Python 3.8+.
#
#   tools\cutter.cmd list
#   tools\cutter.cmd info
#   tools\cutter.cmd test-cut --material paper --unload

$ErrorActionPreference = 'Stop'

. (Join-Path $PSScriptRoot 'inkscape-common.ps1')

$python = Find-InkscapePython
if ($python) {
    Write-Host "Using Inkscape's Python: $python" -ForegroundColor DarkGray
} else {
    $python = Find-OtherPython
    if (-not $python) {
        Write-Host 'Could not find Inkscape (or any Python 3.8+). Install Inkscape from https://inkscape.org and try again.' -ForegroundColor Red
        exit 1
    }
    Write-Host "Inkscape not found; using another Python: $python" -ForegroundColor Yellow
}

$repoRoot = Split-Path $PSScriptRoot -Parent
Push-Location $repoRoot
try {
    & $python -m cutter_engine @args
    $code = $LASTEXITCODE
} finally {
    Pop-Location
}
exit $code
