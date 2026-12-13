"""Command-line tool for testing the engine on real hardware.

    python -m cutter_engine list
    python -m cutter_engine info
    python -m cutter_engine test-cut --material paper
    python -m cutter_engine test-cut --dry-run
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from typing import List, Optional

from . import __version__, gpgl
from .cutter import Cutter, CutterError
from .presets import PRESETS, get_preset
from .profiles import PORTRAIT_3, profile_for_product_id
from .shapes import calibration_forces, calibration_squares, test_square
from .transport import FakeTransport, TransportError, find_devices


def _say(msg: str) -> None:
    print(msg, flush=True)


def cmd_list(args) -> int:
    if sys.platform != "win32":
        _say("Device search works on Windows only.")
        return 1
    devices = find_devices()
    if not devices:
        _say("No Silhouette cutter found. Is it switched on and connected by USB?")
        return 1
    for d in devices:
        p = profile_for_product_id(d.product_id)
        _say("%s  (product id %04X)\n  %s" % (p.name if p else "Unsupported model",
                                              d.product_id or 0, d.path))
    return 0


def cmd_info(args) -> int:
    with Cutter.connect(notify=_say) as c:
        c.initialize()
        _say("Model:    %s%s" % (c.profile.name, "" if c.profile.tested else " (profile not yet verified)"))
        _say("Firmware: %s" % c.firmware())
        _say("Status:   %s" % c.status())
        _say("Width:    %.0f mm, mat %g x %g in (code %s)" % (
            c.profile.width_mm, c.profile.mat_size_in[0], c.profile.mat_size_in[1], c.profile.mat_code))
    return 0


def _settings_from_args(args):
    s = get_preset(args.material)
    if args.force is not None:
        s = replace(s, force=args.force)
    if args.speed is not None:
        s = replace(s, speed=args.speed)
    if args.depth is not None:
        s = replace(s, depth=args.depth)
    if args.passes is not None:
        s = replace(s, passes=args.passes)
    return s


def cmd_calibrate(args) -> int:
    """Cut one small square per force, left to right, to find the right force."""
    settings = _settings_from_args(args)
    if args.steps:
        # "depth:force,depth:force,..."
        steps = [tuple(int(v) for v in s.split(":")) for s in args.steps.split(",")]
        depths = [d for d, _ in steps]
        forces = [f for _, f in steps]
    else:
        forces = ([int(f) for f in args.forces.split(",")] if args.forces
                  else calibration_forces(settings.force))
        depths = [settings.depth] * len(forces)
    squares = calibration_squares(forces, x_mm=args.x, y_mm=args.y)
    groups = [(paths, f, d) for (paths, f), d in zip(squares, depths)]
    _say("Material: %s (speed %d, passes %d)" % (
        PRESETS[args.material][0], settings.speed, settings.passes))
    if args.steps:
        _say("Note: the depth steps only work with an AutoBlade. A manual blade stays as you set it.")
    for i, (f, d) in enumerate(zip(forces, depths), 1):
        _say("  square %d (from the left): blade depth %s, force %d" % (i, d, f))
    if args.dry_run:
        fake = FakeTransport()
        Cutter(fake, PORTRAIT_3, notify=_say, poll_interval_s=0).cut_with_forces(groups, settings)
        _say("Dry run: %d bytes would be sent." % sum(len(w) for w in fake.written))
        return 0
    with Cutter.connect(notify=_say) as c:
        if not args.yes:
            input("Load the mat with the material, then press Enter to cut (Ctrl+C to cancel)... ")
        c.cut_with_forces(groups, settings, progress=lambda pct: _say("  %d%%" % pct))
    _say("Done. Weed each square. The best one cuts the material cleanly without")
    _say("scoring the backing. Tell Claude its number.")
    return 0


def cmd_test_cut(args) -> int:
    settings = _settings_from_args(args)
    paths = test_square(args.size, args.offset)
    if args.dry_run:
        fake = FakeTransport()
        c = Cutter(fake, PORTRAIT_3, notify=_say, poll_interval_s=0)
        c.cut(paths, settings)
        for chunk in fake.written:
            if chunk in (gpgl.CMD_STATUS,):
                continue
            text = chunk.replace(gpgl.CMD_INIT, b"<ESC EOT>").replace(gpgl.ETX, b"\n")
            sys.stdout.write(text.decode("ascii"))
        return 0

    with Cutter.connect(notify=_say) as c:
        s = settings.clamped(c.profile)
        _say("Cutter:   %s" % c.profile.name)
        _say("Material: %s  (blade %s, force %d, speed %d, passes %d)" % (
            PRESETS[args.material][0], s.depth, s.force, s.speed, s.passes))
        if s.depth and not s.pen:
            _say("Manual blade: turn it to %d first. An AutoBlade is set automatically." % s.depth)
        _say("Shape:    %g mm square with a triangle, %g mm from the top-left corner" % (args.size, args.offset))
        if not args.yes:
            input("Load the mat with the material, then press Enter to cut (Ctrl+C to cancel)... ")
        c.cut(paths, settings, progress=lambda pct: _say("  %d%%" % pct))
        _say("Done. To take the mat out, press the unload button on the cutter.")
    return 0


def _pen_setup(c: Cutter) -> None:
    from .gpgl import CutSettings
    c.setup(CutSettings(force=1, speed=8, depth=None, pen=True))


def _wait_quietly(c: Cutter, seconds: float = 25.0) -> str:
    import time
    end = time.monotonic() + seconds
    state = "?"
    time.sleep(1.0)
    while time.monotonic() < end:
        state = c.status()
        if state in ("ready", "unloaded"):
            return state
        time.sleep(0.3)
    return state


def cmd_raw(args) -> int:
    """Send one raw command (debugging)."""
    with Cutter.connect(notify=_say) as c:
        if args.setup:
            _pen_setup(c)
        if args.hex:
            data = bytes.fromhex(args.command.replace(" ", ""))
        else:
            data = gpgl.encode([args.command])
        c.transport.write(data)
        reply = c.transport.read(64, timeout_s=2.0)
        _say("Sent %r, reply %r, status %s" % (data, reply, _wait_quietly(c, 10)))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="cutter_engine", description="Silhouette cutter test tool")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="list connected Silhouette cutters").set_defaults(func=cmd_list)
    sub.add_parser("info", help="show model, firmware and status").set_defaults(func=cmd_info)
    r = sub.add_parser("raw", help="send one raw command (debugging)")
    r.add_argument("command", help='GPGL text such as "FO0", or hex bytes with --hex such as "1B0C"')
    r.add_argument("--hex", action="store_true")
    r.add_argument("--setup", action="store_true", help="set the machine up (pen mode) first")
    r.set_defaults(func=cmd_raw)

    t = sub.add_parser("test-cut", help="cut a small square with a triangle inside")
    t.add_argument("--material", default="paper", choices=list(PRESETS))
    t.add_argument("--force", type=int)
    t.add_argument("--speed", type=int)
    t.add_argument("--depth", type=int)
    t.add_argument("--passes", type=int)
    t.add_argument("--size", type=float, default=20.0, help="square size in mm (default 20)")
    t.add_argument("--offset", type=float, default=10.0, help="distance from the mat corner in mm (default 10)")
    t.add_argument("--yes", action="store_true", help="do not ask before cutting")
    t.add_argument("--dry-run", action="store_true", help="print the commands, do not touch the cutter")
    t.set_defaults(func=cmd_test_cut)

    k = sub.add_parser("calibrate", help="cut 5 small squares with increasing force")
    k.add_argument("--material", default="oracal-651", choices=list(PRESETS))
    k.add_argument("--forces", help="comma-separated forces (default: preset force -4..+4)")
    k.add_argument("--steps", help="depth:force per square, e.g. 2:10,2:18,3:10,3:18,4:18")
    k.add_argument("--force", type=int, help="centre force (default: the preset's)")
    k.add_argument("--speed", type=int)
    k.add_argument("--depth", type=int)
    k.add_argument("--passes", type=int)
    k.add_argument("--x", type=float, default=0.0, help="move right by this many mm")
    k.add_argument("--y", type=float, default=0.0, help="move down by this many mm")
    k.add_argument("--yes", action="store_true", help="do not ask before cutting")
    k.add_argument("--dry-run", action="store_true", help="do not touch the cutter")
    k.set_defaults(func=cmd_calibrate)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (CutterError, TransportError) as e:
        _say("Error: %s" % e)
        return 2
    except KeyboardInterrupt:
        _say("Canceled.")
        return 130
