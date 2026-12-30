#!/usr/bin/env python3
"""Inkscape extension: send the drawing to a Silhouette cutter.

Extensions > RizaCut > Send to Cutter...
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import inkex  # noqa: E402
from inkex import bezier  # noqa: E402

from cutter_engine import Cutter, CutterError, __version__, i18n  # noqa: E402
from cutter_engine.i18n import N_, _  # noqa: E402
from cutter_engine.geometry import bbox_all, order_for_cutting, translate  # noqa: E402
from cutter_engine.gpgl import CutSettings  # noqa: E402
from cutter_engine.presets import PRESETS, get_preset  # noqa: E402
from cutter_engine.shapes import calibration_forces, calibration_squares  # noqa: E402
from cutter_engine.profiles import PORTRAIT_3, profile_for_product_id  # noqa: E402
from cutter_engine.transport import TransportError, find_devices  # noqa: E402

import rizacut_preview  # noqa: E402

LOCALE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "locale")


def inkscape_ui_language(prefs_path=None):
    """The interface language chosen in Inkscape's preferences, or None (= system)."""
    if prefs_path is None:
        profile = os.environ.get("INKSCAPE_PROFILE_DIR")
        if not profile:
            base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
            profile = os.path.join(base, "inkscape")
        prefs_path = os.path.join(profile, "preferences.xml")
    try:
        import xml.etree.ElementTree as ET
        for group in ET.parse(prefs_path).getroot():
            if group.get("id") == "ui":
                return group.get("language") or None
    except Exception:
        pass
    return None


def setup_language():
    """Use Inkscape's interface language. Inkscape normally passes it in LANGUAGE;
    if not, read it from its preferences; otherwise gettext/Windows defaults apply."""
    lang = os.environ.get("LANGUAGE") or inkscape_ui_language()
    i18n.setup(LOCALE_DIR, [lang] if lang else None)

def UNLOAD_HINT() -> str:
    return _("To take the mat out, press the unload button on the cutter.")


def EXPERIMENTAL_NOTE() -> str:
    return _("Experimental: RizaCut has not been verified on a %s yet. Try it with a pen first. "
             "If the head hits something, switch the cutter off.")


# Statuses, translated where they are shown.
_STATUS_WORDS = (N_("ready"), N_("moving"), N_("unloaded"))

# Elements whose content is never drawn directly.
NON_RENDERED = ("defs", "clipPath", "mask", "marker", "pattern", "symbol", "metadata")


class CollectReport:
    def __init__(self):
        self.cut = 0
        self.no_stroke = 0
        self.hidden = 0
        self.text = 0
        self.clones = 0

    def notes(self):
        out = []
        if self.no_stroke:
            out.append(_("%d object(s) without an outline (stroke) were skipped. "
                         "Only objects with a stroke are cut.") % self.no_stroke)
        if self.text:
            out.append(_("%d text object(s) were skipped. Convert text to paths first "
                         "(Path > Object to Path).") % self.text)
        if self.clones:
            out.append(_("%d clone(s) were skipped. Unlink them first "
                         "(Edit > Clone > Unlink Clone).") % self.clones)
        if self.hidden:
            out.append(_("%d hidden object(s) were skipped.") % self.hidden)
        return out


def _tag(el):
    tag = el.tag if isinstance(el.tag, str) else ""
    return tag.rsplit("}", 1)[-1]


def is_hidden(el) -> bool:
    node = el
    while node is not None and isinstance(node.tag, str):
        style = getattr(node, "style", None)
        if style is not None and style.get("display") == "none":
            return True
        if node.get("display") == "none":
            return True
        if (style is not None and style.get("visibility") in ("hidden", "collapse")) or \
                node.get("visibility") in ("hidden", "collapse"):
            return True
        node = node.getparent()
    return False


def in_non_rendered(el) -> bool:
    node = el.getparent()
    while node is not None and isinstance(node.tag, str):
        if _tag(node) in NON_RENDERED:
            return True
        node = node.getparent()
    return False


def has_stroke(el) -> bool:
    try:
        stroke = el.specified_style().get("stroke")
    except Exception:  # older inkex
        stroke = el.style.get("stroke")
    return stroke not in (None, "", "none")


def candidate_elements(svg, selection_only: bool):
    if selection_only and len(svg.selection):
        seen = set()
        for el in svg.selection.values():
            for node in [el] + list(el.descendants()):
                if id(node) not in seen:
                    seen.add(id(node))
                    yield node
    else:
        for node in svg.descendants():
            yield node


def page_origin_uu(svg):
    """Top-left corner of the page in user units: the viewBox's min-x and min-y.

    Most Inkscape documents have "0 0", but drawings from other programs may not,
    and then everything would land that far from the mat corner."""
    try:
        vb = svg.get_viewbox()
        return float(vb[0]), float(vb[1])
    except Exception:
        return 0.0, 0.0


def uu_per_mm(svg) -> float:
    if hasattr(svg, "viewport_to_unit"):
        return svg.viewport_to_unit("1mm")
    return svg.unittouu("1mm")


def collect_paths(svg, selection_only: bool = True, tolerance_mm: float = 0.05):
    """Return (paths in mm, report). Paths are polylines in document coordinates."""
    report = CollectReport()
    scale = uu_per_mm(svg)
    ox, oy = page_origin_uu(svg)
    tol_uu = max(tolerance_mm, 0.005) * scale
    paths = []
    for el in candidate_elements(svg, selection_only):
        if not isinstance(el, inkex.ShapeElement) or isinstance(el, (inkex.Group,)):
            continue
        if in_non_rendered(el) or _tag(el) in NON_RENDERED:
            continue
        if isinstance(el, (inkex.TextElement, inkex.FlowRoot)):
            report.text += 1
            continue
        if isinstance(el, inkex.Use):
            report.clones += 1
            continue
        if isinstance(el, inkex.Image):
            continue
        if _tag(el) in ("tspan", "flowPara", "flowRegion", "textPath", "title", "desc"):
            continue
        if is_hidden(el):
            report.hidden += 1
            continue
        if not has_stroke(el):
            report.no_stroke += 1
            continue
        try:
            path = el.path.to_absolute().transform(el.composed_transform())
        except Exception:
            continue
        csp = path.to_superpath()
        bezier.cspsubdiv(csp, tol_uu)
        added = False
        for sub in csp:
            pts = [((seg[1][0] - ox) / scale, (seg[1][1] - oy) / scale) for seg in sub]
            if len(pts) >= 2:
                paths.append(pts)
                added = True
        if added:
            report.cut += 1
    return paths, report


class SendToCutter(inkex.EffectExtension):
    def add_arguments(self, pars):
        pars.add_argument("--tab", default="cut")
        pars.add_argument("--material", default="paper")
        pars.add_argument("--selection_only", type=inkex.Boolean, default=True)
        pars.add_argument("--x_offset", type=float, default=0.0)
        pars.add_argument("--y_offset", type=float, default=0.0)
        pars.add_argument("--preview", type=inkex.Boolean, default=False)
        pars.add_argument("--show_preview", type=inkex.Boolean, default=True)
        pars.add_argument("--custom", type=inkex.Boolean, default=False)
        pars.add_argument("--force", type=int, default=14)
        pars.add_argument("--speed", type=int, default=8)
        pars.add_argument("--depth", type=int, default=5)
        pars.add_argument("--passes", type=int, default=1)
        pars.add_argument("--tolerance", type=float, default=0.05)
        pars.add_argument("--overcut", type=float, default=0.5)
        pars.add_argument("--cutter_action", default="info")
        pars.add_argument("--curio_mat", default="8.5x6")

    def has_changed(self, ret):
        # We never edit the drawing. Reading transforms can re-format attributes,
        # which would otherwise make Inkscape replace the document (and add an undo step).
        return False

    # Hooks for tests: replaced to inject a fake cutter and a fake window.
    connect = staticmethod(Cutter.connect)
    preview_window = staticmethod(rizacut_preview.show_preview)
    preview_available = staticmethod(rizacut_preview.available)

    def expected_profile(self):
        """The connected cutter's profile if one is plugged in, else Portrait 3."""
        try:
            for dev in find_devices():
                prof = profile_for_product_id(dev.product_id)
                if prof:
                    return self.with_chosen_mat(prof)
        except Exception:
            pass
        return PORTRAIT_3

    def with_chosen_mat(self, prof):
        return prof.with_mat((self.options.curio_mat or "").strip('"'))

    def open_cutter(self):
        cutter = self.connect(notify=self.msg)
        cutter.profile = self.with_chosen_mat(cutter.profile)
        cutter.wait_for_mat = False
        self.log_path = cutter.log_path
        return cutter

    def log_hint(self) -> str:
        """Where the log of an experimental model is, or nothing."""
        return "\n\n" + _("Log file for the developer: %s") % self.log_path if self.log_path else ""

    def page_size_mm(self):
        scale = uu_per_mm(self.svg)
        try:
            box = self.svg.get_page_bbox()
            return box.width / scale, box.height / scale
        except Exception:
            try:
                return self.svg.viewbox_width / scale, self.svg.viewbox_height / scale
            except Exception:
                return None

    def material(self) -> str:
        """The chosen material. Inkscape replays remembered dialog values, so a
        material removed or renamed in a later version must not crash the cut."""
        name = (self.options.material or "").strip('"')
        return name if name in PRESETS else "paper"

    def settings(self) -> CutSettings:
        base = get_preset(self.material())
        if self.options.custom:
            depth = self.options.depth if self.options.depth > 0 else None
            # Keep pen mode: a pen must not get the blade offset or the overcut.
            return CutSettings(force=self.options.force, speed=self.options.speed,
                               depth=None if base.pen else depth, pen=base.pen,
                               passes=self.options.passes, overcut_mm=self.options.overcut)
        return CutSettings(force=base.force, speed=base.speed, depth=base.depth,
                           pen=base.pen, passes=max(base.passes, 1),
                           overcut_mm=self.options.overcut)

    def effect(self):
        setup_language()
        self.log_path = None
        tab = (self.options.tab or "cut").strip('"')
        try:
            if tab == "machine":
                self.machine_action()
            else:
                self.cut_drawing()
        except (CutterError, TransportError) as e:
            raise inkex.AbortExtension(str(e) + self.log_hint())

    # -------------------------------------------------------------- cut
    def cut_drawing(self):
        paths, report = collect_paths(self.svg, self.options.selection_only, self.options.tolerance)
        notes = report.notes()
        if not paths:
            raise inkex.AbortExtension(_("Nothing to cut.") + "\n" + "\n".join(notes))
        paths = translate(paths, self.options.x_offset, self.options.y_offset)
        paths = order_for_cutting(paths)
        box = bbox_all(paths)
        summary = (_("%d object(s), %d cut line(s). Drawing spans %.1f x %.1f mm, "
                     "from %.1f mm right and %.1f mm down of the mat corner.")
                   % (report.cut, len(paths), box[2] - box[0], box[3] - box[1], box[0], box[1]))
        if box[0] < 0 or box[1] < 0:
            raise inkex.AbortExtension(
                _("Part of the drawing is above or left of the page corner (top-left of the mat). "
                  "Move it onto the page, or use the offsets.") + "\n" + summary)
        prof = self.expected_profile()
        settings = self.settings().clamped(prof)
        details = summary + "\n" + self._settings_text(settings, prof)
        if prof.experimental:
            notes.append(EXPERIMENTAL_NOTE() % prof.name)
        check_only = self.options.preview
        if check_only or self.options.show_preview:
            if self.preview_available():
                mat_w = prof.mat_size_in[0] * 25.4
                mat_h = prof.mat_size_in[1] * 25.4
                go = self.preview_window(
                    paths, mat_w, mat_h, prof.width_mm, self.page_size_mm(),
                    _("RizaCut: cut preview (%s)") % prof.name, details, notes,
                    can_cut=not check_only)
                if check_only:
                    return
                if not go:
                    self.msg(_("Canceled. Nothing was sent to the cutter."))
                    return
            elif check_only:
                self.msg(_("Check only, nothing was sent.") + "\n" + details +
                         ("\n" + "\n".join(notes) if notes else ""))
                return
        with self.open_cutter() as cutter:
            cutter.cut(paths, settings)
        self.msg(_("Done.") + " " + summary + ("\n" + "\n".join(notes) if notes else "") +
                 "\n" + UNLOAD_HINT() + self.log_hint())

    def _settings_text(self, s: CutSettings, prof) -> str:
        name = _("custom") if self.options.custom else _(PRESETS[self.material()][0])
        text = _("Settings: %s (blade %s, force %d, speed %d, passes %d).") % (
            name, _("keep") if s.depth is None else s.depth, s.force, s.speed, s.passes)
        if s.depth is not None and not s.pen:
            if prof.autoblade:
                text += "\n" + _("Manual blade: turn it to %d before cutting. An AutoBlade is set "
                                  "automatically.") % s.depth
            else:
                text += "\n" + _("Turn the blade to %d before cutting.") % s.depth
        return text

    # -------------------------------------------------------------- machine tab
    def machine_action(self):
        action = (self.options.cutter_action or "info").strip('"')
        if action == "calibrate":       # older name of the test cut
            action = "test"
        if action not in ("info", "test"):
            action = "info"
        with self.open_cutter() as cutter:
            if action == "info":
                cutter.initialize()
                fw = cutter.firmware()
                self.msg(_("Model: %s\nFirmware: %s\nStatus: %s\nCutting width: %.0f mm, mat %g x %g in")
                         % (cutter.profile.name, fw, _(cutter.status()), cutter.profile.width_mm,
                            cutter.profile.mat_size_in[0], cutter.profile.mat_size_in[1])
                         + "\n\nRizaCut %s, language: %s, Inkscape catalog: %s" % (
                             __version__, i18n.describe(),
                             "found" if os.environ.get("INKEX_GETTEXT_DOMAIN") == "rizacut" else "not found")
                         + ("\n\n" + EXPERIMENTAL_NOTE() % cutter.profile.name
                            if cutter.profile.experimental else "") + self.log_hint())
            else:
                self.test_cut(cutter)

    def test_cut(self, cutter):
        """5 squares in a row; the middle one uses the current settings."""
        settings = self.settings().clamped(cutter.profile)
        forces = calibration_forces(settings.force)
        cutter.cut_with_forces(calibration_squares(
            forces, x_mm=self.options.x_offset, y_mm=self.options.y_offset), settings)
        lines = []
        for i, f in enumerate(forces, 1):
            line = _("Square %d: force %d") % (i, f)
            if f == settings.force:
                line += "  " + _("(current settings)")
            lines.append(line)
        blade = _("keep") if settings.depth is None else settings.depth
        self.msg(self._settings_text(settings, cutter.profile) + "\n\n"
                 + _("Test cut done, from left to right:") + "\n" + "\n".join(lines)
                 + "\n" + _("All squares: speed %d, blade %s.") % (settings.speed, blade)
                 + "\n\n" + _("Peel the squares. The best is the weakest one that cuts cleanly "
                               "without marking the backing.")
                 + "\n" + _("If it is not the current one: on the Advanced tab, tick \"Use these "
                             "settings\" and enter its force, speed %d and blade %s.") % (settings.speed, blade)
                 + "\n" + _("If all are too weak or too strong, enter a higher or lower force there "
                             "and test again.")
                 + "\n" + UNLOAD_HINT() + self.log_hint())


if __name__ == "__main__":
    SendToCutter().run()
