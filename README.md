# Kroy (working name)

Cut your Inkscape drawings on a Silhouette Portrait 3 or 4, straight from the
Inkscape Extensions menu, on Windows 10 and 11. No driver swap, no admin
rights, and Silhouette Studio keeps working.

Status: milestone 1 (engine proof of concept). Nothing to install yet. Test machine: Portrait 3
(Portrait 4 profile included, untested).

## How it will work

- **Inkscape extension** (Python, runs in Inkscape's own Python): picks the
  paths to cut and shows the cut dialog.
- **Cutting engine** (plain Python package): geometry, Portrait 3 and
  Portrait 4 profiles, material presets, GPGL job.
- **USB transport**: talks to the cutter through the USB printer driver Windows
  already installs (usbprint.sys), based on the method proven by
  [SangalaStudio](https://github.com/maketolearn/SangalaStudio) (CC0).
- **Installer**: one-click, per-user Inno Setup installer.

Prior art: [inkscape-silhouette](https://github.com/fablabnbg/inkscape-silhouette) (GPL-2.0).

## Repository layout

- `cutter_engine/` - the cutting engine (Python standard library only, no Inkscape dependency)
- `tools/` - `cutter.cmd`, runs the engine's test tool with Inkscape's Python
- `tests/` - automated tests, run with `python -m unittest discover -s tests -t .`
- `docs/` - plan and test instructions ([hardware test](docs/m1-hardware-test.md))

## Languages

English and Ukrainian.

## License

GPL-2.0-or-later. See [LICENSE](LICENSE).

"Silhouette" and "Portrait" are trademarks of Silhouette America, Inc. This
project is not affiliated with or endorsed by them.
