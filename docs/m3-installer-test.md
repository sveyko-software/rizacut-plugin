# M3 test: the Kroy installer

There are two installers in `D:\SoftDev\cutter-plugin\dist\`. They do the
same job; use one or the other, not both:

- `Kroy-Setup-<version>.msi`: Windows Installer package, for people who
  prefer .msi (also for silent installs: `msiexec /i Kroy-Setup-....msi /qn`).
- `Kroy-Setup-<version>.exe`: the same, with English or Ukrainian screens and
  the driver check (step 4 below).

Both need no administrator rights and install only for your Windows user, into
`%APPDATA%\inkscape\extensions\kroy`.

What it does:

1. It looks for Inkscape 1.2 or newer on any drive (registry first, then
   `Program Files\Inkscape` on every drive).
2. If Inkscape is not found, it installs **nothing**. It says so, offers to
   open the Inkscape download page, and exits.
3. Otherwise it copies the extension, replacing any earlier copy (also the
   one from `tools\install-dev.cmd`).
4. If the cutter's driver was replaced by Zadig (libusb0, WinUSB, libusbK), it
   explains how to switch back to "USB Printing Support". Kroy is installed
   anyway.

The .exe is in English or Ukrainian; on a German Windows it asks which of the
two you want. The .msi shows only Windows' own progress window, and its
"Inkscape not found" message is in English. It has no driver check yet.

## Test steps

1. Close Inkscape.
2. Run `Kroy-Setup-<version>.msi` (or the .exe). Windows SmartScreen may warn, because the
   file is not signed yet: click "More info" > "Run anyway". Code signing
   comes with the release milestone.
3. The .msi installs straight away with a progress bar. The .exe asks for a
   language, then shows "Kroy is installed".
4. Start Inkscape. Open Extensions > Kroy > Send to Cutter and cut something
   small, as in the M2 test.
5. Uninstall: Windows Settings > Apps > "Kroy - Inkscape extension for
   Silhouette cutters" > Uninstall. Then try the other installer the same way. The menu item is gone after you restart
   Inkscape.

Optional, to check the "no Inkscape" case without uninstalling Inkscape: you
can't easily fake it, so skip it unless you have a second PC or a VM without
Inkscape. There it should show the message and leave nothing behind.

## What to report back

- Did it install without errors, and did the menu item work afterwards?
- Did the uninstall remove it?
- Any confusing text, in English or Ukrainian.
