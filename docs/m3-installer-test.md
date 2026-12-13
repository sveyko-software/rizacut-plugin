# M3 test: the Kroy installer

`D:\SoftDev\cutter-plugin\dist\` holds one installer in three forms. They all
show the same screens and do the same checks:

- `Kroy-Setup-<version>.exe`: the easiest one to start. It shows the MSI's own
  screens, in Ukrainian on a Ukrainian Windows and in English otherwise.
- `Kroy-Setup-<version>.msi`: the same installer as a Windows Installer
  package, in English. Ukrainian screens are built in:
  `msiexec /i Kroy-Setup-<version>.msi TRANSFORMS=:1058`.
- `Kroy-Setup-<version>-uk.msi`: the same, in Ukrainian.

None of them needs administrator rights. They install only for your Windows
user, into `%APPDATA%\inkscape\extensions\kroy`.

What the installer does:

1. It looks for Inkscape 1.2 or newer on any drive. It checks the registry
   first, then `Program Files\Inkscape` on every drive.
2. If it doesn't find Inkscape, it installs **nothing**. It says so and
   exits.
3. Otherwise it shows Welcome > Ready to install > progress > Finished. The
   Finished screen says Kroy is installed and what to do next. Any earlier
   copy is replaced, including one from `tools\install-dev.cmd`.
4. If Zadig replaced the cutter's driver (libusb0, WinUSB, libusbK), it
   explains how to switch back to "USB Printing Support". Kroy is installed
   anyway.

Windows does not let an .msi ask which language you want. The language comes
from your Windows display language, which is German on your PC, so you get
English. To see the Ukrainian screens there, use the `-uk.msi`.

## Test steps

1. Close Inkscape.
2. Run the .exe (or one of the .msi files). The files are not signed yet, so
   SmartScreen may warn. Click "More info" > "Run anyway". Code signing comes
   with the release milestone.
3. Click Next > Install > Finish.
4. Start Inkscape. Open Extensions > Kroy > Send to Cutter and cut something
   small.
5. Uninstall in Windows Settings > Apps: "Kroy - Inkscape extension for
   Silhouette cutters" > Uninstall.

## What to report back

- Did install, cutting and uninstall work?
- Do the screens look right, in English and in Ukrainian (`-uk.msi`)?
