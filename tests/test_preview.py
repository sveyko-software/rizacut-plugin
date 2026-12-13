"""Renders the cut preview to a PNG with cairo. Skipped when pycairo is missing."""

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "extension"))

try:
    import cairo
except ImportError:  # pragma: no cover
    cairo = None

import rizacut_preview
from cutter_engine.geometry import order_for_cutting


def square(x, y, s):
    return [(x, y), (x + s, y), (x + s, y + s), (x, y + s), (x, y)]


@unittest.skipIf(cairo is None, "pycairo not installed")
class PreviewRender(unittest.TestCase):
    def test_render_png(self):
        import math
        circle = [(50 + 10 * math.cos(t / 20 * 2 * math.pi), 50 + 10 * math.sin(t / 20 * 2 * math.pi))
                  for t in range(21)]
        paths = order_for_cutting([square(20, 20, 60), circle, square(120, 40, 30), [(20, 150), (180, 150)]])
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, 420, 600)
        ctx = cairo.Context(surf)
        rizacut_preview.draw_preview(ctx, 420, 600, paths, 203.2, 304.8, 203.0, (210.0, 297.0))
        out = os.environ.get("PREVIEW_PNG") or os.path.join(tempfile.gettempdir(), "rizacut_preview_test.png")
        surf.write_to_png(out)
        self.assertGreater(os.path.getsize(out), 1000)


if __name__ == "__main__":
    unittest.main()
