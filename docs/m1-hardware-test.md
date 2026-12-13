# Milestone 1: hardware test on the Portrait 3

This checks that the engine can talk to the cutter and cut a test shape.
Nothing gets installed; the commands run with the Python that comes with Inkscape.

## Before you start

1. Close Silhouette Studio (it holds the USB connection while open).
2. Switch the Portrait 3 on and connect it by USB.
3. Put a sheet of plain copy paper on the cutting mat, aligned to the top-left corner.

## Commands

Open PowerShell or Command Prompt:

```powershell
cd D:\SoftDev\cutter-plugin\repo

tools\cutter.cmd list                      # 1. is the cutter found?
tools\cutter.cmd info                      # 2. model, firmware, status (no movement)
tools\cutter.cmd test-cut --dry-run        # 3. shows the commands, cutter untouched
tools\cutter.cmd test-cut --material paper --unload   # 4. real cut
```

`tools\cutter.cmd` finds Inkscape's Python by itself, on any drive (Windows
registry first, then `Program Files\Inkscape` on every drive). Its first line
says which Python it uses. If Inkscape is not installed it falls back to any
other Python 3.8 or newer, since the engine needs only the standard library.

Step 4 asks you to load the mat (press the load button on the cutter) and then
press Enter. It cuts a 20 mm square with a triangle inside, 10 mm from the mat's
top-left corner, then rolls the mat out.

Useful options for `test-cut`: `--force 10`, `--speed 5`, `--depth 2`,
`--passes 2`, `--size 30`, `--offset 20`, `--material cardstock`
(materials: paper, cardstock, sticker-paper, oracal-651, oracal-641, pen).

To run the automated tests (no cutter needed):

```powershell
python -m unittest discover -s tests -t .
```

## What to report back

- The full output of `list` and `info` (especially the first line, which Python
  was used, and the firmware line).
- If `list` finds nothing while the cutter is on: in Device Manager, check
  whether the cutter shows under "USB devices"/"libusb-win32 devices" instead
  of "Printers"/"USB Printing Support". That means its driver was replaced with
  Zadig earlier, and the engine cannot see it until the original driver is back.
- Did the test shape land where expected, and did it cut cleanly through the
  paper without cutting the mat? If not, which way was it off?
- Any error message, copied exactly.
