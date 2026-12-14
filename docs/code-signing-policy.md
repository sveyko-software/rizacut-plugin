# Code signing policy

**Status: not signed yet.** RizaCut's Windows installers
(`RizaCut-Setup-<version>.exe` and `.msi`) are not code-signed at the moment.
We plan to apply for free code signing for open source projects from
[SignPath Foundation](https://signpath.org/). Once it is approved, releases will
be signed as described below, and this page will say so.

The rules below are the policy that signed releases will follow.

## How releases are signed

- The installers are built from this repository's source only, by GitHub
  Actions ([.github/workflows/build.yml](../.github/workflows/build.yml)), on a
  clean Windows machine. No file is built or changed by hand.
- Only tagged releases are signed. Each signing request is approved by hand by
  an approver (see below) before it is signed.
- Signed files carry the product name "RizaCut" and the release version.

## Team roles

| Role | Members |
|---|---|
| Committers and reviewers | [Valeriy Sveyko](https://github.com/vsveyko) |
| Approvers | [Valeriy Sveyko](https://github.com/vsveyko) |

Changes from anyone else (pull requests) are reviewed by a reviewer before they
are merged. All team members use multi-factor authentication for GitHub and
SignPath.

Contact: valerdos3d@gmail.com

## Privacy

This program will not transfer any information to other networked systems
unless specifically requested by the user or the person installing or operating
it.

RizaCut talks only to the Silhouette cutter connected by USB. It has no network
code. The installer and RizaCut's messages show links to the project's help pages,
which open only when you click them.

## Install and uninstall

The installer changes nothing outside RizaCut's own folder
(`%APPDATA%\inkscape\extensions\rizacut`) and its uninstall entry. It needs no
administrator rights and does not change drivers. To uninstall, use
Windows Settings > Apps (Apps & Features) > RizaCut > Uninstall. This removes
everything the installer added.
