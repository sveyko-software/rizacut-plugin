# Inkscape plugin for Silhouette Portrait 3 and 4: plan

Dec 13, 2026 · @Valeriy Sveyko

## Summary

Recommendation: build a small Windows cutting engine based on SangalaStudio's USB method, wrap it in an Inkscape 1.4 extension, and ship both in one per-user installer that needs no admin rights and no driver change.

The key finding is that SangalaStudio talks to Portrait 3 and Portrait 4 cutters through the USB printer driver Windows already loads (usbprint.sys). That means no Zadig, no libusb, and Silhouette Studio keeps working on the same PC. This is the biggest advantage over the existing inkscape-silhouette extension, whose Windows setup requires replacing the driver with Zadig.

The cutting protocol (GPGL) and the SVG handling can be borrowed from both projects. SangalaStudio is CC0 (public domain), so we can reuse its code freely, including in a closed or commercial product.

**Decided (Dec 13, 2026):** home users, a Portrait 3 as the test machine (Portrait 4 kept as an untested profile), plain cutting first, free and open source under GPL-2.0-or-later, English and Ukrainian UI. All decisions are in the table under Decisions at the end.

## What SangalaStudio gives us

[SangalaStudio](https://github.com/maketolearn/SangalaStudio) is a working, actively maintained (last commit Dec 10, 2026) controller for Silhouette Portrait 3/4 built for schools. It is C# (.NET Framework, compiled with the compiler already in Windows) plus a browser page served from a local loopback server.

- **USB layer (DieCutter.cs):** finds the cutter through the Windows USB-printer device interface (vendor 0B4D, Portrait 3 = product 113A, Portrait 4 = 113F) and opens it with plain CreateFile. User mode, no admin, no driver install.
- **Protocol:** Graphtec GPGL commands (TG mat, FX force, ! speed, M/D move/draw, TB registration-mark scan, ESC ENQ status polling). Commands are sent in 1 KB chunks with a ready check after each chunk.
- **Machine values already in the code:** Portrait 3 has a 203 mm cutting width and mat code 3 (8 x 12 in mat); Portrait 4 has 216 mm and mat code 11 (8.5 x 12 in). Both have the optical eye about 30 mm right of the blade and AutoBlade depth via TF. Portrait 3 is SangalaStudio's default profile, used for any Portrait it does not recognize.
- **SVG to paths:** its own small SVG parser (paths, rects, ellipses, polygons, transforms, Bezier and arc flattening).
- **Print and cut:** prints Silhouette-style registration marks, scans them automatically or manually, then cuts and scores (dashed red = fold/score, solid red = cut).
- **Packaging:** an Inno Setup per-user installer, so it already proves one-click install without admin on Windows.
- **License:** CC0 1.0, effectively public domain.

What it does not give us: no Inkscape integration, a hard-coded color/dash convention for cut vs score, and some machine values are marked in the code as unverified for other models. Its notes record full print-and-cut validation on a Cameo 2 but do not say which Portrait model it was developed on, so we confirm the Portrait 3 values on your machine in M1.

## Comparison with existing work

[inkscape-silhouette](https://github.com/fablabnbg/inkscape-silhouette) already is an Inkscape extension that cuts on Silhouette machines, including the Portrait 3 and Portrait 4 (Portrait 4 added June 2025). Its weak spot is exactly our target platform: Windows setup is manual and needs Zadig to swap the cutter's driver to libusb-win32, which then breaks Silhouette Studio until reverted.

|  | SangalaStudio | inkscape-silhouette | Our plan |
| --- | --- | --- | --- |
| Inkscape integration | None (own browser UI) | Yes, Extensions menu | Yes, Extensions menu |
| Windows USB access | usbprint.sys, no driver change | libusb via Zadig driver swap | usbprint.sys, no driver change |
| Admin rights | None | Needed for Zadig and Program Files copy | None (per-user install) |
| Silhouette Studio still works | Yes | No, until driver reverted | Yes |
| Installer | One-click Inno Setup | Manual copy + pip install | One-click |
| Language | C# | Python (pyusb, numpy, lxml, matplotlib) | Python extension + small engine (see Architecture) |
| Cut features | Cut, score, print-and-cut registration | Cut, pen, multi-pass, registration marks, Bluetooth, overcut, path sorting | Start with cut + pen, add the rest in later milestones |
| License | CC0 (public domain) | GPL-2.0 | GPL-2.0-or-later, open source |
| Portrait 3 and 4 support | Both in its model table; Portrait 3 is the default | Both supported (203 mm and 216 mm), little Windows testing | Reuse both profiles, verify Portrait 3 on your machine |

The short version: inkscape-silhouette has the Inkscape side and richer cutting options; SangalaStudio has the Windows USB and installer side. Our product is the combination, with the Windows experience as the main selling point.

Other options I looked at and set aside: Silhouette's own Silhouette Connect plugin targets Illustrator/CorelDRAW, not Inkscape, and has no public protocol. Generic plotter drivers (HPGL) do not speak GPGL.

## Proposed architecture

Recommendation: write the engine in Python and run it inside Inkscape's own Python, with the USB layer ported from SangalaStudio's C# to Python ctypes. One language, nothing extra to install, and the engine stays independent of Inkscape so it can be tested from a script and reused later.

&#91;embedded content: architecture · Inkscape to cutter, 5 layers\]

The engine is the part we own and test hardest; the Inkscape adapter and installer are thin layers around it.

Alternative considered: reuse SangalaStudio's C# code as a small helper program (cutter.exe) that the extension calls. It reuses tested code as-is, and .NET Framework 4 is already in Windows 10/11, but it means two languages and passing files between processes. I would keep it as a fallback if the Python USB port hits a problem we cannot solve quickly.

## USB access and drivers

Plan: use the driver Windows already installs and never ship a driver of our own in version 1.

When a Portrait 3 or 4 is plugged into Windows 10 or 11, it shows up as "USB Printing Support" on usbprint.sys. Any user-mode program can open that device by its interface path and read/write raw bytes. SangalaStudio proves this works for these Portraits, including reading status and registration replies.

| Option | Admin needed | Breaks Silhouette Studio | Verdict |
| --- | --- | --- | --- |
| usbprint.sys via SetupAPI + CreateFile (Sangala's method) | No | No (only one program can hold the device at a time) | Use this |
| WinUSB or libusb via Zadig/libwdi | Yes, once | Yes, until reverted | Fallback only, if a PC blocks usbprint access |
| Windows print queue (raw printer) | Yes to add a printer | No | Rejected: no read-back, so no status or registration |
| Bluetooth (Portrait 3 and 4 have it) | No | No | Later milestone, not v1 |

Things the engine must handle: Silhouette Studio running and holding the device (Windows error 32, tell the user to close it), a PC where someone already ran Zadig (the usbprint interface disappears; detect and explain how to revert), and corporate or school policies that block raw device access (error 5).

## One-click Windows installer

Plan: a single signed Setup.exe, built with Inno Setup, that installs for the current user without asking for admin rights.

1. Check that Inkscape 1.2 or newer is installed (registry and default paths). Current stable is [Inkscape 1.4.4](https://wiki.inkscape.org/wiki/Release_notes/1.4.4), released May 2026. If Inkscape is missing, the installer installs nothing: it shows a message with a link to inkscape.org and exits.
2. Copy the extension into the user's Inkscape extensions folder (%APPDATA%\\inkscape\\extensions\\our-plugin).
3. Run a quick self-test: find the cutter if it is plugged in and report its model and firmware.
4. Add a Start menu entry for a "Test my cutter" tool and an uninstaller.

**Bundled Python vs Inkscape's Python.** Recommendation: use the Python that ships inside Inkscape and add no packages. The engine needs only the standard library (ctypes for USB) plus lxml and inkex, which Inkscape already includes. That means no pip, no second Python, and a much smaller installer. If a future feature needs an extra library, we vendor a pure-Python copy inside our folder. Bundling our own Python (about 30 MB) only makes sense if we choose the separate-app architecture below.

**Code signing.** Without a code-signing certificate, Windows SmartScreen shows "unknown publisher" warnings. An OV or EV certificate costs roughly 200 to 600 USD a year (approximate, to be checked). Worth budgeting before public release. Because the project is open source, we can also apply for free signing through programs for open source projects, such as SignPath Foundation (eligibility to be checked).

## User experience in Inkscape

The user draws, then picks **Extensions > \[Our name\] > Send to cutter...**. One dialog, three tabs, sensible defaults remembered between runs.

- **Cut tab:** material preset (copy paper, cardstock, vinyl, sticker paper, pen), which uses a table of speed, force and blade depth; mat size (Portrait 3 8 x 12 in, Portrait 4 8.5 x 12 in, or no mat); "cut selection only" checkbox; preview checkbox.
- **What gets cut:** by default every visible stroke. Option to map by color or by layer, for example red = cut, blue = score, black = pen. This matches how SangalaStudio already separates cut and score.
- **Print and cut tab (later milestone):** a separate menu item adds registration marks to the page, the user prints, then sends the cut with automatic mark scan.
- **Machine tab:** detected model and firmware, test cut (a small square and triangle), mat load and unload buttons.
- **During the cut:** Inkscape shows its "extension is working" window with Cancel; our dialog reports progress and errors in plain words ("Close Silhouette Studio and try again").

Geometry details the engine takes care of: page units and document scale, object transforms, converting text and shapes to paths, flattening curves, ordering paths to reduce travel, cutting inner shapes before outer ones so pieces do not shift, and optional overcut on closed shapes.

## Licensing

Decision: release everything as free, open source software under **GPL-2.0-or-later**, with the source on a public repository once v1 works. This is not legal advice.

| Source | License | What it means for us |
| --- | --- | --- |
| SangalaStudio | CC0 1.0 | Reuse anything, any license, no attribution required (a credit is polite). |
| inkscape-silhouette | GPL-2.0 | Copying its code makes our distributed product GPL too, with source published. Reading it to learn the protocol is fine. |
| inkex (Inkscape's Python library) | GPL-2.0 or later | An extension that imports inkex is usually treated as GPL when distributed. Most Inkscape extensions are GPL for this reason. |
| Inno Setup | Free, permissive | Fine for commercial installers. |

Why GPL-2.0-or-later for home users:

- It matches Inkscape and inkex, so there is no question about whether our extension may import them.
- It lets us copy proven code from inkscape-silhouette (path ordering, overcut, registration marks) instead of rewriting it. CC0 code from SangalaStudio can go into a GPL project with no conditions.
- Home users trust free, open tools that talk to their hardware, and other hobbyists can report bugs and add machine profiles.
- The obligation is light: anyone who redistributes the plugin must share the source too. We give it away anyway.

What we give up: nobody, including us, can later sell a closed version built on this code. If a paid product ever comes up, it would need new code.

**Trademarks.** "Silhouette" and "Portrait" belong to Silhouette America. We can say "works with Silhouette Portrait 3 and 4", but should not use those names or their logo in our product name. The GPGL protocol was reverse-engineered by the community for interoperability, which both reference projects rely on.

## Risks

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| A firmware update from Silhouette changes the protocol or blocks third-party access | Low to medium | High | Read firmware version on connect, keep a list of tested versions, warn on unknown ones. |
| Some PCs block raw USB access (school or company policy) | Medium in managed IT | Medium | Clear error message; optional admin-only WinUSB fallback in a later version. |
| Silhouette Studio or its background service holds the device | High | Low | Detect error 32 and tell the user exactly what to close. |
| Wrong force, speed or depth ruins material or blades | Medium | Medium | Conservative presets, a test-cut button, per-material table we calibrate on real hardware. |
| Inkscape changes its extension API (1.x to 2.0) | Medium over 2 years | Medium | Keep the inkex adapter thin; the engine does not depend on Inkscape. |
| Long cuts block Inkscape's window | Certain for big jobs | Low | Accept for v1 (Inkscape shows a Cancel window); later, hand the job to a small background helper. |
| SmartScreen and antivirus warnings on an unsigned installer | High without signing | Medium | Buy a code-signing certificate before public release. |
| We have only one test machine | High | Medium | Find a beta tester who owns a Portrait 4 (we only have a Portrait 3), and test on clean Windows 10 and 11 VMs with USB pass-through. |
| GPL obligations if we copy inkscape-silhouette code into a closed product | Settled | High | The whole project is GPL-2.0-or-later, so copying inkscape-silhouette code is allowed. |

## Milestones

Each milestone ends with a test on the real cutter before the next starts. Nothing is coded, pushed or published until you approve M0.

&#91;embedded content: milestones · 6 phases, M0 to M5\]

Durations are my estimate, not based on a measured pace. M4's size depends on which features you choose in the questions below.

## Decisions

All questions are answered. Where Valeriy asked for my suggestion, the table shows what I chose.

| Topic | Decision | Effect on the plan |
| --- | --- | --- |
| Users | Home users | Per-user installer with no admin; managed-PC fallbacks are low priority. |
| License | Free and open source, GPL-2.0-or-later (my suggestion) | See Licensing. |
| Test hardware | One Portrait 3 (corrected Dec 13, not a Portrait 4) | M1 tests on real hardware. |
| Other models | Portrait 3 first; Portrait 4 profile kept but untested | Engine keeps a machine-profile table so models can be added later by testers who own them. |
| Silhouette Studio | May be required to be closed while cutting | Detect it holding the device and tell the user to close it. |
| v1 jobs | Plain cutting | Pen, score and print-and-cut move to M4 or later. |
| What gets cut (my suggestion) | Every visible path with a stroke; if something is selected, only the selection | Simple to explain. Cutting by color or layer comes in M4, with red = cut as the first rule. |
| Materials | Paper and Oracal vinyl | First presets: copy paper 80 g/m2, cardstock 200 to 250 g/m2, Oracal 641 and 651 vinyl (kiss cut through vinyl, not backing). Speed, force and depth are calibrated on your machine in M1. |
| Inkscape missing | Just tell the user | Installer installs nothing; it shows a message with a link to inkscape.org and exits (confirmed Dec 13). |
| Name and languages (my suggestion) | Working name "Kroy" (from the Ukrainian word for cutting pattern); English and Ukrainian UI | Inkscape extensions support translations through gettext, so both languages ship in v1. Name can still change before release. |
| Code signing | Apply for free open source signing first | Paid certificate only if that is refused. |
| Code location | D:\\SoftDev\\cutter-plugin on your PC, git repo in the repo subfolder; GitHub repo private while building, public at release | Set up in M0. |

No questions are open.

## Sources

- [SangalaStudio repository](https://github.com/maketolearn/SangalaStudio): README, LICENSE (CC0), DieCutter.cs, SangalaServer.cs, Windows installer script. Read Dec 13, 2026.
- [inkscape-silhouette repository](https://github.com/fablabnbg/inkscape-silhouette): README Windows section, LICENSE (GPL-2.0), silhouette/Graphtec.py, sendto\_silhouette.inx. Read Dec 13, 2026.
- [Inkscape 1.4.4 release notes](https://wiki.inkscape.org/wiki/Release_notes/1.4.4)
