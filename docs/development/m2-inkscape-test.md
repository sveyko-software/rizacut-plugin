# Milestone 2: cutting from Inkscape

## Install the extension (developer install)

Open PowerShell or Command Prompt:

```powershell
cd D:\SoftDev\cutter-plugin\repo
tools\install-dev.cmd
```

It finds Inkscape first and installs nothing if Inkscape is missing. It copies
the extension to `%APPDATA%\inkscape\extensions\kroy`. Run it again after each
update. Then restart Inkscape.

## Test

1. Close Silhouette Studio.
2. In Inkscape, draw a few shapes on the page with an outline (stroke), for
   example a rectangle with a circle inside it. Fill does not matter.
3. Open **Extensions > Kroy > Send to Cutter...**
4. On the **Cut** tab pick **Copy paper** and click **Apply**. A preview window
   opens: it shows the mat, your page, every cut line in red with its order
   number (1 = first cut, green dot), and the blade-up moves as dashed lines.
5. Put paper on the mat, load the mat, and click **Cut now** in the preview
   (or **Cancel**). Inkscape waits while the cutter works, then shows "Done".

**Preview only, do not cut** opens the same window with just a Close button.
**Show a preview before cutting** can be turned off to cut straight away.

How the drawing maps to the mat: the top-left corner of the Inkscape page is
the top-left corner of the mat. Use **Move right / Move down** to shift the cut.

What gets cut: every visible object with a stroke. Hidden layers, objects
without a stroke, text (convert it with Path > Object to Path first) and clones
are skipped, and the message says how many were skipped. If something is
selected, only the selection is cut (you can turn this off on the Cut tab).
Inner shapes are cut before the shapes around them, so pieces stay in place.

The **Cutter** tab can show cutter information or cut the 20 mm test square.
To take the mat out, press the unload button on the cutter. The **Advanced** tab sets force, speed, depth and passes by hand.

## Ukrainian interface

The extension follows Inkscape's interface language. To try it in Ukrainian:
Edit > Preferences > Interface > Language > Ukrainian (uk), then restart
Inkscape. The dialog, the preview window and the messages are then in
Ukrainian. With any other language (German too) they stay in English.

## What to report back

- Did the menu item appear, and did the dialog open?
- Did the cut land where the shapes are on the page, at the right size?
- Anything confusing in the dialog or the messages.
- In Ukrainian: any wording that sounds wrong or unnatural.
