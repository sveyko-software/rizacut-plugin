# RizaCut

Cut your Inkscape drawings on a Silhouette Portrait cutter, straight from the
Inkscape **Extensions** menu, on Windows 10 and 11. No driver swap, no
administrator rights, and Silhouette Studio keeps working.

[Українською нижче](#українська)

## Features

- **Extensions > RizaCut > Send to Cutter** cuts every visible object with an
  outline (stroke), or only the selection.
- A preview window shows the mat, the cut lines in cutting order and the
  moves, before anything is sent.
- Material presets (copy paper and Oracal/Oramask 810 tested on a Portrait 3),
  your own force, speed, blade and passes, and a pen mode for drawing.
- A **test cut** of 5 small squares to find the right force for a new material.
- Inner shapes are cut before the shapes around them, and closed shapes get a
  small overcut so corners separate cleanly.
- English and Ukrainian, following Inkscape's interface language.

## Requirements

- Windows 10 or 11.
- Inkscape 1.2 or newer, installed with its installer (the RizaCut installer
  installs nothing if it can't find Inkscape).
- A Silhouette **Portrait 3** (tested). The Portrait 4 profile is included but
  not yet tested on hardware. The first **Curio** (not the Curio 2) is
  experimental: left tool holder only, see the
  [user guide](docs/user-guide.md#curio-experimental).
- The cutter on the standard Windows driver "USB Printing Support", which
  Windows installs by itself. If another program swapped it with Zadig, see
  [troubleshooting](docs/troubleshooting.md).

## Install

Download `RizaCut-Setup-<version>.msi` (or the `.exe`, which shows the same
screens) from the [Releases](https://github.com/sveyko-software/rizacut-plugin/releases)
page and run it. It installs for the current user only. Restart Inkscape, then
open **Extensions > RizaCut > Send to Cutter**. To remove RizaCut, use Windows
**Settings > Apps**.

The installers are not code-signed yet, so Windows SmartScreen may warn about
an unknown publisher: choose **More info > Run anyway**. Free code signing
provided by [SignPath.io](https://about.signpath.io/), certificate by
[SignPath Foundation](https://signpath.org/), is planned (see the
[code signing policy](docs/code-signing-policy.md)).

## Documentation

- [User guide](docs/user-guide.md) (English/Ukrainian): cutting, materials, test cut
- [Troubleshooting](docs/troubleshooting.md) (English/Ukrainian)
- [Changes](CHANGELOG.md)
- [Code signing policy](docs/code-signing-policy.md)

## Contact

- Bugs and feature requests: [GitHub issues](https://github.com/sveyko-software/rizacut-plugin/issues)
- Everything else: valerdos3d@gmail.com
- Security problems: see [SECURITY.md](SECURITY.md)

## Support RizaCut

RizaCut is free. If it saves you time, you can support it through
[GitHub Sponsors](https://github.com/sponsors/vsveyko) or
[Ko-fi](https://ko-fi.com/valerdos). Thank you!

## Known limitations

- Text must be converted to paths first (Path > Object to Path), and clones
  unlinked (Edit > Clone > Unlink Clone).
- Positions are measured from the top-left corner of the first page. In a
  multi-page document, shapes on other pages are placed relative to page 1.
- No print-and-cut (registration marks) yet.

## Development

- `cutter_engine/` - the cutting engine: GPGL commands, machine profiles,
  presets, geometry and USB access through usbprint.sys (Python standard
  library only, no Inkscape dependency). `python -m cutter_engine --help` is a
  command-line test tool; on Windows run it through `tools\cutter.cmd`, which
  uses Inkscape's Python.
- `extension/` - the Inkscape extension (`rizacut_send.inx`, `rizacut_send.py`, the
  preview window `rizacut_preview.py`) and its translations.
- `installer/msi/` - the per-user WiX 5 MSI and the Burn `.exe` wrapper, built
  by GitHub Actions (`.github/workflows/build.yml`). A `v*` tag must match
  `__version__` in `cutter_engine/__init__.py`.
- `tools/install-dev.cmd` - copies the extension into Inkscape for testing.
- `tests/` - run with `python -m unittest discover -s tests -t .`; the extension
  tests need `inkex` (see the workflow).

Translations live in `po/` (gettext domain `rizacut`). After changing a message:

```
python tools/i18n.py update    # add new strings to po/*.po
# translate the empty msgstr entries
python tools/i18n.py compile   # build extension/locale/<lang>/LC_MESSAGES/rizacut.mo
```

The USB method comes from
[SangalaStudio](https://github.com/maketolearn/SangalaStudio) (CC0). Prior art:
[inkscape-silhouette](https://github.com/fablabnbg/inkscape-silhouette)
(GPL-2.0).

## Українська

RizaCut вирізає малюнки з Inkscape на плотерах Silhouette Portrait прямо з меню
**Додатки** в Windows 10 і 11. Без заміни драйвера, без прав адміністратора,
і Silhouette Studio працює далі.

- Потрібні: Windows 10 або 11, Inkscape 1.2 або новіший, плотер **Portrait 3**
  (перевірено; профіль Portrait 4 є, але ще не перевірений). Перший **Curio**
  (не Curio 2) підтримується експериментально.
- Встановлення: завантажте `RizaCut-Setup-<версія>.msi` (або `.exe`) зі сторінки
  [Releases](https://github.com/sveyko-software/rizacut-plugin/releases) і запустіть.
  Перезапустіть Inkscape і відкрийте **Додатки > RizaCut > Надіслати на плотер**.
- [Посібник користувача](docs/user-guide.md#українська) ·
  [Усунення несправностей](docs/troubleshooting.md#українська)
- Підтримати проєкт: [GitHub Sponsors](https://github.com/sponsors/vsveyko) або
  [Ko-fi](https://ko-fi.com/valerdos)

## License

GPL-2.0-or-later. See [LICENSE](LICENSE).

"Silhouette" and "Portrait" are trademarks of Silhouette America, Inc. This
project is not affiliated with or endorsed by them.
