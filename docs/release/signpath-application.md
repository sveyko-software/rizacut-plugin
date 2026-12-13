# SignPath Foundation application: draft answers

For Valeriy to submit at https://signpath.org/ (Apply). Submit after RizaCut 1.0 is
public and released. Everything below is a draft: check and adjust before sending.

## Before applying

1. Turn on two-factor authentication on GitHub
   (Settings > Password and authentication > Two-factor authentication).
   SignPath requires it for every team member.
2. RizaCut 1.0 is released on GitHub, unsigned, with the .exe and .msi attached.
3. `docs/code-signing-policy.md` is in the repository and linked from the README
   with the words "Code signing policy" (also on the releases page text).

## Form answers

| Field | Answer |
|---|---|
| Project name | RizaCut |
| Repository | https://github.com/sveyko-software/rizacut-plugin |
| Homepage | https://github.com/sveyko-software/rizacut-plugin |
| Description | RizaCut is a free Inkscape extension that cuts drawings on Silhouette Portrait 3 and Portrait 4 vinyl/paper cutters on Windows, without Silhouette Studio and without replacing the cutter's USB driver. It has a one-click per-user installer (.exe and .msi). |
| License | GPL-2.0-or-later (OSI approved). Based on SangalaStudio (CC0). |
| Code signing policy URL | https://github.com/sveyko-software/rizacut-plugin/blob/main/docs/code-signing-policy.md |
| Download / releases | https://github.com/sveyko-software/rizacut-plugin/releases |
| Build system | GitHub Actions, windows-latest runner, WiX Toolset 5 (MSI + Burn bundle). Workflow: .github/workflows/build.yml |
| Artifacts to sign | RizaCut-Setup-<version>.msi, RizaCut-Setup-<version>.exe (Burn bundle; its embedded MSI and the RizaCutCA.dll custom action) |
| Platform | Windows 10/11, x64 |
| Team | Valeriy Sveyko (GitHub: vsveyko): author, reviewer, approver |
| Why signing | Home users download the installer; unsigned installers trigger SmartScreen warnings that stop many of them. |
| Proprietary parts | None. Runs on Inkscape's own Python; uses Windows' built-in usbprint driver through SetupAPI. |
| Network access | None. |

## After approval (I can do this part)

- Add the SignPath GitHub Action step to build.yml for tagged releases
  (submit signing request, wait for manual approval, attach signed files).
- The publisher Windows shows will be "SignPath Foundation".
