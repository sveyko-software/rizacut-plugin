"""Cut preview window for the Inkscape extension.

Draws the mat, the page, the cut lines in cutting order (numbered), and the
moves between them. Uses GTK 3 and cairo, which ship with Inkscape 1.x.
"""

from __future__ import annotations

import math
from typing import List, Optional, Sequence, Tuple

try:
    from cutter_engine.i18n import _
except ImportError:  # used on its own
    def _(message: str) -> str:
        return message

Point = Tuple[float, float]

# Colors (r, g, b)
BG = (0.93, 0.93, 0.93)
MAT = (1.0, 1.0, 1.0)
GRID = (0.88, 0.88, 0.88)
EDGE = (0.45, 0.45, 0.45)
PAGE = (0.30, 0.50, 0.85)
CUT = (0.80, 0.10, 0.10)
FIRST = (0.10, 0.60, 0.20)
TRAVEL = (0.55, 0.55, 0.55)
TEXT = (0.15, 0.15, 0.15)


def available() -> bool:
    try:
        import gi  # noqa: F401
        gi.require_version("Gtk", "3.0")
        from gi.repository import Gtk  # noqa: F401
        return True
    except Exception:
        return False


def draw_preview(ctx, width: float, height: float, paths: Sequence[Sequence[Point]],
                 mat_w_mm: float, mat_h_mm: float, cut_w_mm: float,
                 page_mm: Optional[Tuple[float, float]] = None,
                 max_labels: int = 60) -> None:
    """Draw onto a cairo context of the given size (pixels)."""
    margin = 24.0
    scale = min((width - 2 * margin) / mat_w_mm, (height - 2 * margin) / mat_h_mm)
    ox = (width - mat_w_mm * scale) / 2
    oy = (height - mat_h_mm * scale) / 2

    def X(mm):
        return ox + mm * scale

    def Y(mm):
        return oy + mm * scale

    ctx.set_source_rgb(*BG)
    ctx.paint()

    # Mat with a 1-inch grid
    ctx.set_source_rgb(*MAT)
    ctx.rectangle(X(0), Y(0), mat_w_mm * scale, mat_h_mm * scale)
    ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(1)
    step = 25.4
    x = step
    while x < mat_w_mm:
        ctx.move_to(X(x), Y(0)); ctx.line_to(X(x), Y(mat_h_mm))
        x += step
    y = step
    while y < mat_h_mm:
        ctx.move_to(X(0), Y(y)); ctx.line_to(X(mat_w_mm), Y(y))
        y += step
    ctx.stroke()
    ctx.set_source_rgb(*EDGE)
    ctx.rectangle(X(0), Y(0), mat_w_mm * scale, mat_h_mm * scale)
    ctx.stroke()

    # Which edge feeds first
    ctx.set_source_rgb(*TEXT)
    ctx.select_font_face("Sans", 0, 0)
    ctx.set_font_size(10)
    ctx.move_to(X(0), Y(0) - 8)
    ctx.show_text("\u2191 " + _("this edge goes into the cutter first"))

    # Cutting width limit
    if cut_w_mm < mat_w_mm:
        ctx.set_dash([4, 4])
        ctx.move_to(X(cut_w_mm), Y(0)); ctx.line_to(X(cut_w_mm), Y(mat_h_mm))
        ctx.stroke()
        ctx.set_dash([])

    # Inkscape page
    if page_mm:
        ctx.set_source_rgba(*PAGE, 0.8)
        ctx.set_line_width(1.2)
        ctx.rectangle(X(0), Y(0), page_mm[0] * scale, page_mm[1] * scale)
        ctx.stroke()

    # Travel moves (tool up)
    pos = (0.0, 0.0)
    ctx.set_source_rgb(*TRAVEL)
    ctx.set_line_width(0.8)
    ctx.set_dash([3, 3])
    for p in paths:
        if len(p) < 2:
            continue
        ctx.move_to(X(pos[0]), Y(pos[1])); ctx.line_to(X(p[0][0]), Y(p[0][1]))
        pos = p[-1]
    ctx.stroke()
    ctx.set_dash([])

    # Cut lines
    ctx.set_source_rgb(*CUT)
    ctx.set_line_width(1.6)
    ctx.set_line_join(1)  # round
    for p in paths:
        if len(p) < 2:
            continue
        ctx.move_to(X(p[0][0]), Y(p[0][1]))
        for px, py in p[1:]:
            ctx.line_to(X(px), Y(py))
        ctx.stroke()

    # Start points and order numbers
    ctx.select_font_face("Sans", 0, 1)
    ctx.set_font_size(10)
    for i, p in enumerate(paths):
        if len(p) < 2:
            continue
        sx, sy = X(p[0][0]), Y(p[0][1])
        ctx.set_source_rgb(*(FIRST if i == 0 else CUT))
        ctx.arc(sx, sy, 3.0, 0, 2 * math.pi)
        ctx.fill()
        if i < max_labels:
            label = str(i + 1)
            ctx.set_source_rgba(1, 1, 1, 0.85)
            ext = ctx.text_extents(label)
            ctx.rectangle(sx + 4, sy - ext.height - 5, ext.x_advance + 4, ext.height + 4)
            ctx.fill()
            ctx.set_source_rgb(*TEXT)
            ctx.move_to(sx + 6, sy - 3)
            ctx.show_text(label)


def show_preview(paths: Sequence[Sequence[Point]], mat_w_mm: float, mat_h_mm: float,
                 cut_w_mm: float, page_mm: Optional[Tuple[float, float]],
                 title: str, summary: str, notes: List[str], can_cut: bool) -> bool:
    """Show the preview window. Returns True if the user clicked Cut."""
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import GLib, Gtk

    result = {"cut": False}

    win = Gtk.Window(title=title)
    win.set_default_size(560, 780)
    win.set_position(Gtk.WindowPosition.CENTER)
    win.set_keep_above(True)

    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    box.set_border_width(10)
    win.add(box)

    area = Gtk.DrawingArea()
    area.set_size_request(380, 520)
    area.connect("draw", lambda w, ctx: draw_preview(
        ctx, w.get_allocated_width(), w.get_allocated_height(),
        paths, mat_w_mm, mat_h_mm, cut_w_mm, page_mm))
    box.pack_start(area, True, True, 0)

    legend = Gtk.Label()
    legend.set_markup(
        '<span foreground="#cc1a1a">━ %s</span>    '
        '<span foreground="#1a9933">●</span> %s    '
        '<span foreground="#8c8c8c">┅ %s</span>    '
        '<span foreground="#4d80d9">▭ %s</span>' % tuple(
            GLib.markup_escape_text(t) for t in (
                _("cut line"), _("first cut"), _("move (blade up)"), _("Inkscape page"))))
    box.pack_start(legend, False, False, 0)

    text = Gtk.Label(label=summary + ("\n" + "\n".join(notes) if notes else ""))
    text.set_line_wrap(True)
    text.set_xalign(0)
    box.pack_start(text, False, False, 0)

    buttons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
    box.pack_start(buttons, False, False, 0)

    def finish(cut: bool):
        result["cut"] = cut
        win.destroy()

    if can_cut:
        cancel = Gtk.Button(label=_("Cancel"))
        cancel.connect("clicked", lambda *_: finish(False))
        go = Gtk.Button(label=_("Cut now"))
        go.get_style_context().add_class("suggested-action")
        go.connect("clicked", lambda *_: finish(True))
        buttons.pack_end(go, False, False, 0)
        buttons.pack_end(cancel, False, False, 0)
        go.grab_focus()
    else:
        close = Gtk.Button(label=_("Close"))
        close.connect("clicked", lambda *_: finish(False))
        buttons.pack_end(close, False, False, 0)

    win.connect("destroy", lambda *_: Gtk.main_quit())
    win.show_all()
    Gtk.main()
    return result["cut"]
