"""High-level cutter control: connect, set up, cut.

There is no unload: no command we tried rolls the mat out on the Portrait 3
(FO0, ESC FF, M0,0, H, negative moves were tried). Users press the
cutter's own unload button."""

from __future__ import annotations

import time
from typing import Callable, Iterable, List, Optional, Sequence, Tuple

from . import gpgl, joblog
from .i18n import _
from .geometry import add_overcut
from .gpgl import CutSettings, Path
from .profiles import MachineProfile, profile_for_product_id, profile_from_firmware
from .transport import (TROUBLESHOOTING_URL, Transport, TransportError, find_devices,
                        foreign_drivers, open_device)


class CutterError(Exception):
    pass


class CutterNotFoundError(CutterError):
    pass


class UnsupportedMachineError(CutterError):
    pass


Notify = Callable[[str], None]


def _quiet(_msg: str) -> None:
    pass


class Cutter:
    """One connected cutter. Use ``Cutter.connect()`` or pass a transport."""

    def __init__(self, transport: Transport, profile: MachineProfile,
                 notify: Notify = _quiet, poll_interval_s: float = 0.1):
        self.transport = transport
        self.profile = profile
        self.notify = notify
        self.poll_interval_s = poll_interval_s
        self.firmware_version: Optional[str] = None
        # True: wait (up to the timeout) for the user to load the mat, as the CLI
        # does. False: stop at once with a clear message. Inkscape shows messages
        # only after the extension ends, so waiting there looks like a hang.
        self.wait_for_mat = True
        self.log_path: Optional[str] = None   # set when the job is logged (experimental models)

    # ------------------------------------------------------------ connect
    @classmethod
    def connect(cls, notify: Notify = _quiet) -> "Cutter":
        devices = find_devices()
        if not devices:
            foreign = foreign_drivers()
            if foreign:
                raise CutterNotFoundError(
                    _("The cutter (%s) uses the \"%s\" driver, probably installed by Zadig for "
                      "another program. RizaCut needs the standard Windows driver \"USB Printing "
                      "Support\". How to switch back: %s") % (foreign[0][0], foreign[0][1], TROUBLESHOOTING_URL))
            raise CutterNotFoundError(
                _("No Silhouette cutter found. Is it switched on and connected by USB?")
                + " " + _("Help: %s") % TROUBLESHOOTING_URL)
        dev = devices[0]
        profile = profile_for_product_id(dev.product_id)
        if profile is None:
            raise UnsupportedMachineError(
                _("Found a Silhouette device with product id %s, which this version "
                  "does not support yet (supported: Portrait 3, Portrait 4; experimental: Curio).")
                % ("%04X" % dev.product_id if dev.product_id is not None else "unknown"))
        transport = open_device(dev.path)
        if not profile.experimental:
            return cls(transport, profile, notify)
        transport, log_path = joblog.start(transport, profile.name)
        cutter = cls(transport, profile, notify)
        cutter.log_path = log_path
        return cutter

    def close(self) -> None:
        self.transport.close()

    def __enter__(self) -> "Cutter":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # ------------------------------------------------------------ low level
    def _send(self, commands: Iterable[str]) -> None:
        self.transport.write(gpgl.encode(commands))

    def _drain(self) -> None:
        while self.transport.read(64, timeout_s=0.2):
            pass

    def initialize(self) -> None:
        self.transport.write(gpgl.CMD_INIT)

    def firmware(self) -> str:
        self._send(["FG"])
        reply = gpgl.clean_reply(self.transport.read(64, timeout_s=3.0))
        self.firmware_version = reply or None
        return reply or "(no reply)"

    def status(self) -> str:
        self.transport.write(gpgl.CMD_STATUS)
        return gpgl.parse_status(self.transport.read(64, timeout_s=2.0))

    def wait_ready(self, timeout_s: float = 120.0, busy_timeout_s: float = 1800.0) -> None:
        """Poll until the cutter is ready.

        ``timeout_s`` limits waiting while the cutter is not busy (no reply, no
        mat, unknown state). While it reports "moving" it is working through the
        commands it has buffered, which at a slow speed can take minutes per
        chunk, so then only ``busy_timeout_s`` applies.
        """
        start = time.monotonic()
        deadline = start + timeout_s
        told_to_load = False
        while True:
            state = self.status()
            now = time.monotonic()
            if state == "ready":
                return
            if state == "unloaded" and not self.wait_for_mat:
                raise CutterError(_("No mat is loaded. Push the mat gently against the rollers, "
                                    "press the load button on the cutter, then try again."))
            if state == "unloaded" and not told_to_load:
                self.notify(_("Load the cutting mat into the cutter..."))
                told_to_load = True
            if state == "moving":
                deadline = max(deadline, min(now + timeout_s, start + busy_timeout_s))
            if now > deadline:
                raise CutterError(_("The cutter did not become ready (last status: %s).") % state)
            time.sleep(self.poll_interval_s)

    # ------------------------------------------------------------ jobs
    def check_firmware_matches(self) -> None:
        """Warn if the firmware reports a different model than the USB id."""
        if not self.firmware_version:
            return
        fw_profile = profile_from_firmware(self.firmware_version)
        if fw_profile is not None and fw_profile.product_id != self.profile.product_id:
            self.notify(_("Note: USB id says %s but firmware says %r.")
                        % (self.profile.name, self.firmware_version))

    def setup(self, settings: CutSettings, media_length_mm: Optional[float] = None) -> None:
        """Initialize the machine and send mat, force, speed and blade settings."""
        if media_length_mm is None:
            media_length_mm = self.profile.mat_length_mm
        self.initialize()
        self.firmware()
        self.check_firmware_matches()
        self._send(gpgl.setup_commands(self.profile, settings, media_length_mm))
        self.wait_ready()

    def check_bounds(self, paths: Sequence[Path], media_length_mm: float) -> None:
        eps = 0.01    # mm; a point exactly on the mat's edge may be off by a rounding error
        for path in paths:
            for x, y in path:
                if (x < -eps or y < -eps or x > self.profile.width_mm + eps
                        or y > media_length_mm + eps):
                    raise CutterError(
                        _("Point (%.1f mm, %.1f mm) is outside the cutting area "
                          "(%.0f x %.0f mm).") % (x, y, self.profile.width_mm, media_length_mm))

    def cut(self, paths: Sequence[Path], settings: CutSettings,
            media_length_mm: Optional[float] = None, return_to_start: bool = False,
            progress: Optional[Callable[[int], None]] = None) -> None:
        """Set up the machine and cut ``paths`` (polylines in mm from the mat's top-left)."""
        if media_length_mm is None:
            media_length_mm = self.profile.mat_length_mm
        paths = [p for p in paths if len(p) >= 2]
        if not paths:
            raise CutterError(_("Nothing to cut."))
        if not settings.pen:
            paths = add_overcut(paths, settings.overcut_mm)
        self.check_bounds(paths, media_length_mm)
        self.setup(settings, media_length_mm)
        passes = max(1, settings.passes)
        self._send_job(gpgl.path_commands(paths) * passes, paths, return_to_start, progress)

    def cut_with_forces(self, groups: Sequence[tuple], settings: CutSettings,
                        media_length_mm: Optional[float] = None,
                        progress: Optional[Callable[[int], None]] = None) -> None:
        """Cut several groups of paths in one job, each with its own force.

        Used for calibration: one setup, then the force changes between groups,
        so the mat is not re-initialized in between. A group is (paths, force) or
        (paths, force, depth); a depth changes the AutoBlade depth before it.
        """
        groups = [tuple(g) + (None,) * (3 - len(g)) for g in groups]
        if media_length_mm is None:
            media_length_mm = self.profile.mat_length_mm
        groups = [([p for p in g if len(p) >= 2], f, d) for g, f, d in groups]
        if not settings.pen:
            groups = [(add_overcut(g, settings.overcut_mm), f, d) for g, f, d in groups]
        all_paths = [p for g, _, _ in groups for p in g]
        if not all_paths:
            raise CutterError(_("Nothing to cut."))
        self.check_bounds(all_paths, media_length_mm)
        self.setup(settings, media_length_mm)
        commands: List[str] = []
        current_depth = settings.depth
        for paths, force, depth in groups:
            if (depth is not None and depth != current_depth and not settings.pen
                    and self.profile.autoblade):
                commands += gpgl.depth_commands(depth)
                current_depth = depth
            commands.append(gpgl.force_command(force, self.profile.classic_commands))
            commands += gpgl.path_commands(paths) * max(1, settings.passes)
        self._send_job(commands, all_paths, False, progress)

    def _send_job(self, commands: List[str], paths: Sequence[Path], return_to_start: bool,
                  progress: Optional[Callable[[int], None]]) -> None:
        data = gpgl.encode(commands)
        sent = 0
        for chunk in gpgl.chunks(data):
            self.transport.write(chunk)
            self.wait_ready()
            sent += len(chunk)
            if progress:
                progress(int(100 * sent / len(data)))

        max_y = max(y for p in paths for _, y in p)
        self._send(gpgl.end_commands(return_to_start, max_y, self.profile.classic_commands))
        self.wait_ready()
