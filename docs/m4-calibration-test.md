# M4 test: find the right force for Oracal 810 (and other materials)

New in this build:

- **Calibration cut.** It cuts 5 small squares of 7 mm in one run (about 5 x 1 cm in all), left to
  right, each with a little more force. Each square has a smaller square inside,
  which is cut first. You weed them and tell me which one is best. I then put
  that force into the preset.
- **Overcut.** Closed shapes are cut 0.5 mm past their starting point, so the
  corner where the cut starts and ends separates cleanly. You can change it on
  the Advanced tab ("Overcut for closed shapes", 0 = off). It is never used with
  the pen.

## Oracal 810 test (uses only a 6 x 2 cm piece)

1. Install the new build from `D:\SoftDev\cutter-plugin\dist\` (the .exe or
   the .msi) and restart Inkscape.
2. The squares are cut 10 to 57 mm right and 10 to 17 mm down from the mat's
   top-left corner. Stick the sheet so that this area is covered: a 6 x 2 cm
   piece at the top-left corner is enough. If the sheet sits elsewhere, set
   "Move right / Move down" on the Cut tab, which moves the squares. Load the
   mat with the cutter's button.
3. In Inkscape: Extensions > Kroy > Send to Cutter.
   - On the **Cut** tab, set the material to "Oracal/Oramask 810 stencil film (kiss cut)".
   - On the **Cutter** tab, choose "Find the right force", then click Apply.
4. Inkscape lists the force of each square (by default 6, 8, 10, 12 and 14).
   Unload the mat and weed each square: peel off the frame around it, then
   the small inner square.
5. Tell me:
   - the number of the best square, counted from the left. That is the
     weakest one that peels off cleanly without cutting into the backing
     paper;
   - whether the weakest square didn't cut through, or the strongest cut
     into the backing.

The same without Inkscape, from `D:\SoftDev\cutter-plugin\repo`:

```
tools\cutter.cmd calibrate --material oramask-810
tools\cutter.cmd calibrate --material oramask-810 --forces 4,6,8,10,12 --x 20 --y 5
```

## Paper (later)

The same with copy paper: material "Copy paper, 80 g/m²". The best square is
the weakest one that falls out cleanly.

## Results (Dec 13, 2026)

Valeriy's Portrait 3 has a **manual blade**, set to 5. The AutoBlade command
(TF) does not change it, so every test ran at blade 5 and only force and speed
changed. The tests found:

| Material | Blade | Force | Speed |
|---|---|---|---|
| Oracal/Oramask 810 stencil film | 5 | 6 | 3 |
| Copy paper 80 g/m² | 5 | 6 | 8 |

Kroy shows the blade number with every cut ("Manual blade: turn it to 5").
With an AutoBlade the cutter sets it itself.

### Presets not calibrated yet

These use Silhouette Studio's own values for the Portrait (from the material
table Studio installs, `Resources/SPEC_S/condition*.csv`, cutter class
"portrait"). Note the shallower blades: turn the manual blade before cutting.

| Preset | Studio material | Blade | Force | Speed |
|---|---|---|---|---|
| Cardstock 200-250 g/m² | Cardstock | 3 | 20 | 4 |
| Sticker paper | Printable Sticker Paper | 2 | 14 | 8 |
| Oracal 651 / 641 | Vinyl | 1 | 10 | 5 |

For comparison, Studio's values for the two calibrated materials are
Print Paper 2/15/10 and Stencil 3/33/2: a deeper blade (5) needs much less
force, which matches the calibration.
