# Shared helpers: find Inkscape and its Python on any drive.

function Get-InkscapeRoots {
    $roots = New-Object System.Collections.Generic.List[string]
    $uninstallKeys = @(
        'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*',
        'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*',
        'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*'
    )
    foreach ($key in $uninstallKeys) {
        Get-ItemProperty -Path $key -ErrorAction SilentlyContinue |
            Where-Object { $_.DisplayName -like 'Inkscape*' } |
            ForEach-Object {
                if ($_.InstallLocation) { $roots.Add($_.InstallLocation.Trim('"')) }
                if ($_.DisplayIcon) {
                    $icon = ($_.DisplayIcon -replace ',\s*-?\d+$', '').Trim('"')
                    $roots.Add((Split-Path (Split-Path $icon -Parent) -Parent))
                }
            }
    }
    foreach ($key in @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\inkscape.exe',
                       'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\inkscape.exe')) {
        $item = Get-ItemProperty -Path $key -ErrorAction SilentlyContinue
        if ($item -and $item.'(default)') {
            $exe = $item.'(default)'.Trim('"')
            $roots.Add((Split-Path (Split-Path $exe -Parent) -Parent))
        }
    }
    if (Get-Command Get-AppxPackage -ErrorAction SilentlyContinue) {
        try {
            Get-AppxPackage -Name '*Inkscape*' -ErrorAction SilentlyContinue | ForEach-Object {
                $roots.Add($_.InstallLocation)
                $roots.Add((Join-Path $_.InstallLocation 'VFS\ProgramFilesX64\Inkscape'))
            }
        } catch { }
    }
    Get-PSDrive -PSProvider FileSystem -ErrorAction SilentlyContinue |
        Where-Object { $_.Free -ne $null } |
        ForEach-Object { $roots.Add((Join-Path $_.Root 'Program Files\Inkscape')) }
    return $roots | Where-Object { $_ } | Select-Object -Unique
}

function Find-InkscapePython {
    foreach ($root in Get-InkscapeRoots) {
        $py = Join-Path $root 'bin\python.exe'
        if (Test-Path -LiteralPath $py) { return $py }
    }
    return $null
}

function Find-OtherPython {
    foreach ($cmd in @('py', 'python')) {
        $found = Get-Command $cmd -ErrorAction SilentlyContinue
        if (-not $found) { continue }
        try {
            if ($cmd -eq 'py') { $out = & py -3 -c "import sys; print(sys.executable); print(sys.version_info >= (3, 8))" 2>$null }
            else { $out = & python -c "import sys; print(sys.executable); print(sys.version_info >= (3, 8))" 2>$null }
        } catch { continue }
        if ($out -and $out.Count -ge 2 -and $out[1] -eq 'True') { return $out[0] }
    }
    return $null
}
