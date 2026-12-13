# Milestone 1: hardware test on the Portrait 3

This checks that the engine can talk to the cutter and cut a test shape.
Nothing gets installed; the commands run with the Python that comes with Inkscape.

## Before you start

1. Close Silhouette Studio (it holds the USB connection while open).
2. Switch the Portrait 3 on and connect it by USB.
3. Put a sheet of plain copy paper on the cutting mat, aligned to the top-left corner.

## Commands (PowerShell)

```powershell
cd D:\SoftDev\cutter-plugin\repo
$py = "D:\Program Files\Inkscape\bin\python.exe"   # Valeriy's PC; usually C:\Program Files\Inkscape

& $py -m cutter_engine list            # 1. is the cutter found?
& $py -m cutter_engine info            # 2. model, firmware, status (no movement)
& $py -m cutter_engine test-cut --dry-run   # 3. shows the commands, cutter untouched
& $py -m cutter_engine test-cut --material paper --unload   # 4. real cut
```

Step 4 asks you to load the mat (press the load button on the cutter) and then
press Enter. It cuts a 20 mm square with a triangle inside, 10 mm from the mat's
top-left corner, then rolls the mat out.

Useful options for `test-cut`: `--force 10`, `--speed 5`, `--depth 2`,
`--passes 2`, `--size 30`, `--offset 20`, `--material cardstock`
(materials: paper, cardstock, sticker-paper, oracal-651, oracal-641, pen).

To run the automated tests (no cutter needed):

```powershell
& $py -m unittest discover -s tests -t .
```

## What to report back

- The full output of `list` and `info` (especially the firmware line).
- Did the test shape land where expected, and did it cut cleanly through the
  paper without cutting the mat? If not, which way was it off?
- Any error message, copied exactly.
