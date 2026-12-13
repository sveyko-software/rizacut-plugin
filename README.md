# Kroy (working name)

Cut your Inkscape drawings on a Silhouette Portrait 3 or 4, straight from the
Inkscape Extensions menu, on Windows 10 and 11. No driver swap, no admin
rights, and Silhouette Studio keeps working.

Status: preparing 1.0 (extension, cutting engine and installer work). Install with
`Kroy-Setup-<version>.msi` or `.exe`; developer install: `tools\install-dev.cmd`.
Tested on: Portrait 3 (Portrait 4 profile included, untested). See the
[user guide](docs/user-guide.md).

## How it will work

- **Inkscape extension** (Python, runs in Inkscape's own Python): picks the
  paths to cut and shows the cut dialog.
- **Cutting engine** (plain Python package): geometry, Portrait 3 and
  Portrait 4 profiles, material presets, GPGL job.
- **USB transport**: talks to the cutter through the USB printer driver Windows
  already installs (usbprint.sys), based on the method proven by
  [SangalaStudio](https://github.com/maketolearn/SangalaStudio) (CC0).
- **Installer**: per-user MSI (WiX), with a Setup.exe wrapper that shows the same screens.

Prior art: [inkscape-silhouette](https://github.com/fablabnbg/inkscape-silhouette) (GPL-2.0).

## Repository layout

- `cutter_engine/` - the cutting engine (Python standard library only, no Inkscape dependency)
- `extension/` - the Inkscape extension (`kroy_send.inx` + `kroy_send.py`)
- `tools/` - `cutter.cmd` (engine test tool), `install-dev.cmd` (copies the extension into Inkscape)
- `tests/` - automated tests, run with `python -m unittest discover -s tests -t .`
- `docs/` - plan, [troubleshooting](docs/troubleshooting.md) (English/Ukrainian) and test instructions

## Languages

English and Ukrainian. The extension follows Inkscape's interface language.

Translations live in `po/` (gettext domain `kroy`). After changing a message:

```
python tools/i18n.py update    # add new strings to po/*.po
# translate the empty msgstr entries
python tools/i18n.py compile   # build extension/locale/<lang>/LC_MESSAGES/kroy.mo
```

## License

GPL-2.0-or-later. See [LICENSE](LICENSE).

"Silhouette" and "Portrait" are trademarks of Silhouette America, Inc. This
project is not affiliated with or endorsed by them.
