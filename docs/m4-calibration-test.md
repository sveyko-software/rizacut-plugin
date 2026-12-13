# M4 test: find the right force for Oracal vinyl (and paper)

New in this build:

- **Calibration cut.** It cuts 5 small squares of 10 mm in one run, left to
  right, each with a little more force. Each square has a smaller square inside,
  which is cut first. You weed them and tell me which one is best. I then put
  that force into the preset.
- **Overcut.** Closed shapes are cut 0.5 mm past their starting point, so the
  corner where the cut starts and ends separates cleanly. You can change it on
  the Advanced tab ("Overcut for closed shapes", 0 = off). It is never used with
  the pen.

## Oracal test

1. Install the new build from `D:\SoftDev\cutter-plugin\dist\` (the .exe or
   the .msi) and restart Inkscape.
2. Stick a piece of Oracal 651, at least 9 x 3 cm, onto the mat at the top
   left. Load the mat with the cutter's button.
3. In Inkscape: Extensions > Kroy > Send to Cutter.
   - On the **Cut** tab, set the material to "Oracal 651 vinyl (kiss cut)".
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
tools\cutter.cmd calibrate --material oracal-651
tools\cutter.cmd calibrate --material oracal-651 --forces 4,6,8,10,12
```

## Paper (later)

The same with copy paper: material "Copy paper, 80 g/m²". The best square is
the weakest one that falls out cleanly.
