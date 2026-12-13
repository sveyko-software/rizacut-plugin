"""Command-line tool for testing the engine on real hardware.

    python -m cutter_engine list
    python -m cutter_engine info
    python -m cutter_engine test-cut --material paper
    python -m cutter_engine test-cut --dry-run
    python -m cutter_engine unload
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
from .shapes import test_square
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
        _say("Material: %s  (force %d, speed %d, depth %s, passes %d)" % (
            PRESETS[args.material][0], s.force, s.speed, s.depth, s.passes))
        _say("Shape:    %g mm square with a triangle, %g mm from the top-left corner" % (args.size, args.offset))
        if not args.yes:
            input("Load the mat with the material, then press Enter to cut (Ctrl+C to cancel)... ")
        c.cut(paths, settings, progress=lambda pct: _say("  %d%%" % pct))
        _say("Done.")
        if args.unload:
            c.unload()
    return 0


def cmd_unload(args) -> int:
    with Cutter.connect(notify=_say) as c:
        c.unload(standalone=True)
    return 0


def _pen_setup(c: Cutter) -> None:
    from .gpgl import CutSettings
    c.setup(CutSettings(force=1, speed=8, depth=None, pen=True))


def _send_steps(*steps):
    """Send GPGL commands one by one, waiting for the machine after each."""
    def run(c: Cutter) -> None:
        for step in steps:
            c.transport.write(gpgl.encode([step]))
            _wait_quietly(c)
    return run


# Round 1 (Dec 13) on the Portrait 3: FO0 rolled the mat IN, ESC FF and a bare
# M0,0 right after setup did nothing. Round 2 tries these:
UNLOAD_CANDIDATES = [
    ("in+M0,0", "roll 100 mm in, then back with M0,0 (the unload after a cut)",
     _send_steps("M2000,0", "M0,0")),
    ("H", "home command H", _send_steps("H")),
    ("neg-origin", "allow negative positions, then roll 320 mm toward you",
     _send_steps("\\-6400,0", "M-6400,0")),
    ("FO-neg", "feed with a negative distance (FO-6400)", _send_steps("FO-6400")),
]

ANSWERS = {"o": "rolled out completely", "f": "moved toward me, but stayed in",
           "i": "moved in (away from me)", "n": "did nothing"}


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


def cmd_find_unload(args) -> int:
    """Guided test: try each known unload command, ask the user what happened."""
    results = []
    with Cutter.connect(notify=_say) as c:
        _say("This tries %d ways to roll the mat out. For each one:" % len(UNLOAD_CANDIDATES))
        _say("if the mat is out, load it with the cutter's own button. Press Enter and watch the mat.\n")
        for i, (key, label, send) in enumerate(UNLOAD_CANDIDATES, 1):
            answer = input("Test %d of %d: %s. Make sure the mat is loaded, then press Enter (s = skip): "
                           % (i, len(UNLOAD_CANDIDATES), label)).strip().lower()
            if answer == "s":
                continue
            _pen_setup(c)
            send(c)
            state = _wait_quietly(c)
            ok = ""
            while ok not in ANSWERS:
                ok = input("  Status: %s. What did the mat do? o = rolled out completely, "
                           "f = moved toward you but stayed in, i = moved in, n = nothing: "
                           % state).strip().lower()[:1]
            results.append("%s=%s" % (key, ok))
        _say("")
        _say("Result: " + " ".join(results) + "   <- please send this line to Claude")
    return 0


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
    sub.add_parser("unload", help="roll the mat out").set_defaults(func=cmd_unload)
    sub.add_parser("find-unload", help="guided test of the possible unload commands").set_defaults(func=cmd_find_unload)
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
    t.add_argument("--unload", action="store_true", help="roll the mat out afterwards")
    t.add_argument("--dry-run", action="store_true", help="print the commands, do not touch the cutter")
    t.set_defaults(func=cmd_test_cut)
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
