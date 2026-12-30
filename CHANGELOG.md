# Changelog

## 1.1.0 (in development)

- Experimental support for the first Silhouette **Curio** (not the Curio 2): pen
  and plain cutting with the left tool holder, on the 8.5 x 6 or 8.5 x 12 inch mat.
  Not verified on a real machine yet.
- Jobs on experimental models are logged to `rizacut-log.txt` in the Windows temp
  folder, so testers can send us the file. RizaCut itself sends it nowhere.
- A drawing exactly as large as the mat is no longer refused because of rounding
  (all models).
- The commands sent to the Portrait 3 and 4 are unchanged.

## 1.0.0 (December 2026)

First release. (Development builds were called "Kroy"; installing RizaCut replaces them.)

### Cutting
- Inkscape extension: **Extensions > RizaCut > Send to Cutter**, with Cut,
  Advanced, Cutter and About tabs.
- Cuts every visible object with an outline (stroke), or only the selection.
  Paths, shapes and groups with transforms are cut; text and clones are skipped
  with a note (convert them to paths first).
- Preview window before cutting (optional), and a "preview only" mode.
- Position on the mat (move right / move down). The page's top-left corner is
  the mat's top-left corner.
- 0.5 mm overcut on closed shapes, so their start point is cut through.
- Material presets: copy paper and Oracal/Oramask 810 tested on a Portrait 3;
  cardstock, sticker paper and Oracal 651/641 vinyl use Silhouette Studio's own
  Portrait values. A pen preset for drawing.
- Advanced settings: force, speed, blade, passes, overcut and curve accuracy.
- Manual blades: RizaCut says which number to turn the blade to. An AutoBlade is
  set automatically.
- **Test cut**: 5 small squares in a row, the middle one with the current
  settings, the others weaker or stronger.
- Settings are remembered between runs.
- Clear messages when no cutter is found, the cutter is busy, or no mat is
  loaded. The mat is loaded and unloaded with the cutter's own buttons (the
  cutter has no command for it).

### Cutter connection
- Silhouette Portrait 3 (tested, firmware V5.02) and Portrait 4 (profile
  included, not tested yet).
- Uses the USB printer driver Windows already has. No Zadig, no driver change,
  no administrator rights, and Silhouette Studio keeps working.
- Detects a Zadig/libusb/WinUSB driver and links to the fix.

### Installer
- One installer in two forms: `.msi` and a Setup `.exe` that wraps it. Both show
  the same screens, in English or Ukrainian.
- Per-user install, no administrator rights.
- Installs nothing if Inkscape is not installed; finds Inkscape on any drive.
- One entry in Apps & Features; uninstall removes everything.

### Languages
- English and Ukrainian, following Inkscape's interface language.

### Documentation
- [User guide](docs/user-guide.md) and [troubleshooting](docs/troubleshooting.md),
  in English and Ukrainian.
