#!/usr/bin/env python3
"""Inkscape extension: send the drawing to a Silhouette cutter.

Extensions > Kroy > Send to Cutter...
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import inkex  # noqa: E402
from inkex import bezier  # noqa: E402

from cutter_engine import Cutter, CutterError  # noqa: E402
from cutter_engine.geometry import bbox_all, order_for_cutting, translate  # noqa: E402
from cutter_engine.gpgl import CutSettings  # noqa: E402
from cutter_engine.presets import PRESETS, get_preset  # noqa: E402
from cutter_engine.shapes import test_square  # noqa: E402
from cutter_engine.transport import TransportError  # noqa: E402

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
            out.append("%d object(s) without an outline (stroke) were skipped. "
                       "Only objects with a stroke are cut." % self.no_stroke)
        if self.text:
            out.append("%d text object(s) were skipped. Convert text to paths first "
                       "(Path > Object to Path)." % self.text)
        if self.clones:
            out.append("%d clone(s) were skipped. Unlink them first "
                       "(Edit > Clone > Unlink Clone)." % self.clones)
        if self.hidden:
            out.append("%d hidden object(s) were skipped." % self.hidden)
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


def uu_per_mm(svg) -> float:
    if hasattr(svg, "viewport_to_unit"):
        return svg.viewport_to_unit("1mm")
    return svg.unittouu("1mm")


def collect_paths(svg, selection_only: bool = True, tolerance_mm: float = 0.05):
    """Return (paths in mm, report). Paths are polylines in document coordinates."""
    report = CollectReport()
    scale = uu_per_mm(svg)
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
            pts = [(seg[1][0] / scale, seg[1][1] / scale) for seg in sub]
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
        pars.add_argument("--unload", type=inkex.Boolean, default=True)
        pars.add_argument("--preview", type=inkex.Boolean, default=False)
        pars.add_argument("--custom", type=inkex.Boolean, default=False)
        pars.add_argument("--force", type=int, default=14)
        pars.add_argument("--speed", type=int, default=8)
        pars.add_argument("--depth", type=int, default=3)
        pars.add_argument("--passes", type=int, default=1)
        pars.add_argument("--tolerance", type=float, default=0.05)
        pars.add_argument("--machine_action", default="info")

    def has_changed(self, ret):
        # We never edit the drawing. Reading transforms can re-format attributes,
        # which would otherwise make Inkscape replace the document (and add an undo step).
        return False

    # Hook for tests: replaced to inject a fake cutter.
    connect = staticmethod(Cutter.connect)

    def settings(self) -> CutSettings:
        if self.options.custom:
            depth = self.options.depth if self.options.depth > 0 else None
            return CutSettings(force=self.options.force, speed=self.options.speed,
                               depth=depth, passes=self.options.passes)
        base = get_preset(self.options.material)
        return CutSettings(force=base.force, speed=base.speed, depth=base.depth,
                           pen=base.pen, passes=max(base.passes, 1))

    def effect(self):
        tab = (self.options.tab or "cut").strip('"')
        try:
            if tab == "machine":
                self.machine_action()
            else:
                self.cut_drawing()
        except (CutterError, TransportError) as e:
            raise inkex.AbortExtension(str(e))

    # -------------------------------------------------------------- cut
    def cut_drawing(self):
        paths, report = collect_paths(self.svg, self.options.selection_only, self.options.tolerance)
        notes = report.notes()
        if not paths:
            raise inkex.AbortExtension("Nothing to cut.\n" + "\n".join(notes))
        paths = translate(paths, self.options.x_offset, self.options.y_offset)
        paths = order_for_cutting(paths)
        box = bbox_all(paths)
        summary = ("%d object(s), %d cut line(s). Drawing spans %.1f x %.1f mm, "
                   "from %.1f mm right and %.1f mm down of the mat corner."
                   % (report.cut, len(paths), box[2] - box[0], box[3] - box[1], box[0], box[1]))
        if box[0] < 0 or box[1] < 0:
            raise inkex.AbortExtension(
                "Part of the drawing is above or left of the page corner (top-left of the mat). "
                "Move it onto the page, or use the offsets.\n" + summary)
        settings = self.settings()
        if self.options.preview:
            self.msg("Check only, nothing was sent.\n" + summary + "\n" +
                     self._settings_text(settings) + ("\n" + "\n".join(notes) if notes else ""))
            return
        with self.connect(notify=self.msg) as cutter:
            cutter.cut(paths, settings)
            if self.options.unload:
                cutter.unload()
        self.msg("Done. " + summary + ("\n" + "\n".join(notes) if notes else ""))

    def _settings_text(self, s: CutSettings) -> str:
        name = "custom" if self.options.custom else PRESETS[self.options.material][0]
        return "Settings: %s (force %d, speed %d, depth %s, passes %d)." % (
            name, s.force, s.speed, "keep" if s.depth is None else s.depth, s.passes)

    # -------------------------------------------------------------- machine tab
    def machine_action(self):
        action = (self.options.machine_action or "info").strip('"')
        with self.connect(notify=self.msg) as cutter:
            if action == "info":
                cutter.initialize()
                fw = cutter.firmware()
                self.msg("Model: %s\nFirmware: %s\nStatus: %s\nCutting width: %.0f mm, mat %g x %g in"
                         % (cutter.profile.name, fw, cutter.status(), cutter.profile.width_mm,
                            cutter.profile.mat_size_in[0], cutter.profile.mat_size_in[1]))
            elif action == "test":
                cutter.cut(test_square(), self.settings())
                cutter.unload()
                self.msg("Test cut done: a 20 mm square with a triangle, 10 mm from the mat corner.")
            elif action == "unload":
                cutter.initialize()
                cutter.firmware()
                cutter.unload()


if __name__ == "__main__":
    SendToCutter().run()
