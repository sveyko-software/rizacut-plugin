"""Graphtec GPGL commands used by Silhouette cutters. Pure functions, no I/O.

Protocol notes (from SangalaStudio, CC0, and fablabnbg/inkscape-silhouette):

* Commands are ASCII, each terminated by ETX (0x03).
* Units are Silhouette Units: 1 mm = 20 SU.
* Coordinates are y-first: ``M y,x`` moves with the tool up, ``D y,x`` draws.
  y runs in the feed direction (into the machine), x across the carriage.
* Escape sequences: ESC EOT initializes, ESC ENQ asks for status.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Iterator, List, Optional, Sequence, Tuple

from .profiles import MachineProfile

ETX = b"\x03"
ESC = b"\x1b"
CMD_INIT = ESC + b"\x04"
CMD_STATUS = ESC + b"\x05"

SU_PER_MM = 20
CHUNK_SIZE = 1024

Point = Tuple[float, float]   # (x_mm, y_mm), x across, y along the feed
Path = Sequence[Point]


@dataclass(frozen=True)
class CutSettings:
    force: int               # 1..33
    speed: int               # 1..30
    depth: Optional[int]     # AutoBlade depth 0..10, None = leave as is
    pen: bool = False
    passes: int = 1
    blade_offset_mm: float = 0.9
    overcut_mm: float = 0.5  # closed shapes are cut this much past their start (not with a pen)

    def clamped(self, profile: MachineProfile) -> "CutSettings":
        depth = self.depth
        if depth is not None:
            depth = max(0, min(10, depth))
        return CutSettings(
            force=max(1, min(profile.max_force, self.force)),
            speed=max(1, min(profile.max_speed, self.speed)),
            depth=depth,
            pen=self.pen,
            passes=max(1, self.passes),
            blade_offset_mm=max(0.0, self.blade_offset_mm),
            overcut_mm=max(0.0, min(5.0, self.overcut_mm)),
        )


def su(mm: float) -> int:
    return int(round(mm * SU_PER_MM))


def encode(commands: Iterable[str]) -> bytes:
    return b"".join(c.encode("ascii") + ETX for c in commands)


def setup_commands(profile: MachineProfile, settings: CutSettings,
                   media_length_mm: float) -> List[str]:
    """Commands sent after ESC EOT and the firmware query, before cutting.

    This is SangalaStudio's Setup() sequence, which matches what
    inkscape-silhouette sends for the Cameo 4 product line (the Portrait 3
    and 4 belong to it).
    """
    s = settings.clamped(profile)
    if profile.classic_commands:
        return _classic_setup_commands(profile, s, media_length_mm)
    cmds = [
        "TG" + profile.mat_code,                       # cutting mat
        "FN0", "TB50,0",                               # portrait orientation
        "\\0,0",                                       # lower-left boundary
        "Z%d,%d" % (su(media_length_mm), su(profile.width_mm)),  # upper-right
        "FX%d,1" % s.force,                            # force, tool 1
        "TJ0",                                         # acceleration 0
        "!%d,1" % s.speed,                             # speed, tool 1
        "FC0,1,1",                                     # cutter offset, first pass
        "FE0,1",                                       # lift between paths
    ]
    if s.pen:
        cmds += ["FF0,0,1", "FF0,0,1"]                 # no corner sharpening
    else:
        cmds += ["FF1,0,1", "FF1,1,1"]
    cmds += [
        "FX%d,1" % s.force,                            # force again (as Studio does)
        "TJ3",                                         # acceleration 3
        "FC%d,1,1" % (0 if s.pen else su(s.blade_offset_mm)),
    ]
    if not s.pen and profile.autoblade and s.depth is not None and s.depth > 0:
        cmds.append("TF%d,1" % s.depth)                # AutoBlade depth
    return cmds


def _classic_setup_commands(profile: MachineProfile, s: CutSettings,
                            media_length_mm: float) -> List[str]:
    """Setup for machines that take force, speed and offset without a tool number.

    The order follows what inkscape-silhouette's Curio branch sends.
    """
    return [
        "TG" + profile.mat_code,                       # cutting mat
        "FN0", "TB50,0",                               # portrait orientation
        "\\0,0",                                       # lower-left boundary
        "Z%d,%d" % (su(media_length_mm), su(profile.width_mm)),  # upper-right
        "FW300",                                       # media: custom
        "J1",                                          # left tool holder
        "!%d" % s.speed,
        "FX%d" % s.force,
        "FC%d" % (0 if s.pen else su(s.blade_offset_mm)),
        "FY1",                                         # no track enhancing
        "FN0", "TB50,0",
        "\\0,0",                                       # boundary again, before drawing
        "Z%d,%d" % (su(media_length_mm), su(profile.width_mm)),
        "L0",                                          # solid line
        "FE0,0",
        "FF0,0,0",                                     # no corner sharpening
    ]


def path_commands(paths: Iterable[Path]) -> List[str]:
    """Move/draw commands for polylines given in mm. Repeated points are dropped."""
    cmds: List[str] = []
    for path in paths:
        if len(path) < 2:
            continue
        x0, y0 = path[0]
        last = (su(y0), su(x0))
        cmds.append("M%d,%d" % last)
        for x, y in path[1:]:
            pt = (su(y), su(x))
            if pt != last:
                cmds.append("D%d,%d" % pt)
                last = pt
    return cmds


def force_command(force: int, classic: bool = False) -> str:
    """Change the tool force mid-job (as SangalaStudio does between passes)."""
    return ("FX%d" if classic else "FX%d,1") % max(1, min(33, int(force)))


def depth_commands(depth: int) -> List[str]:
    """Change the AutoBlade depth mid-job: reset, then tap to the depth (SangalaStudio)."""
    return ["FY1", "TF%d,1" % max(1, min(10, int(depth)))]


def end_commands(return_to_start: bool, max_y_mm: float, classic: bool = False) -> List[str]:
    if classic:
        return ["H"]                                   # back to the start
    if return_to_start:
        return ["L0", "\\0,0", "M0,0", "J0", "FN0", "TB50,0"]
    # Move clear of the cut. Do not send SO0: it re-homes the origin
    # (SangalaStudio finding).
    return ["M%d,0" % su(max_y_mm + 10)]


def chunks(data: bytes, size: int = CHUNK_SIZE) -> Iterator[bytes]:
    """Split data into pieces of at most ``size`` bytes, cut only after an ETX.

    A single command longer than ``size`` is sent whole.
    """
    off = 0
    n = len(data)
    while off < n:
        end = min(off + size, n)
        if end < n:
            cut = data.rfind(ETX, off, end)
            if cut >= off:
                end = cut + 1
            else:
                nxt = data.find(ETX, end)
                end = n if nxt < 0 else nxt + 1
        yield data[off:end]
        off = end


STATUS_NAMES = {"0": "ready", "1": "moving", "2": "unloaded"}


def clean_reply(resp: bytes) -> str:
    return resp.decode("ascii", "replace").strip("\x03\x00 \r\n")


def parse_status(resp: bytes) -> str:
    text = clean_reply(resp)
    return STATUS_NAMES.get(text, text or "no reply")
