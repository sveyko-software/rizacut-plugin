"""Runs the Inkscape extension on sample drawings. Skipped when inkex is not installed."""

import io
import os
import sys
import unittest
from contextlib import redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "extension"))

try:
    import inkex  # noqa: F401
    import rizacut_send
except ImportError:  # pragma: no cover
    rizacut_send = None

from cutter_engine import gpgl
from cutter_engine.cutter import Cutter
from cutter_engine.profiles import PORTRAIT_3
from cutter_engine.transport import FakeTransport


def data(name):
    return os.path.join(HERE, "data", name)


class ExtensionBase(unittest.TestCase):
    profile = PORTRAIT_3

    def setUp(self):
        self._lang = os.environ.get("LANGUAGE")
        os.environ["LANGUAGE"] = "en"

    def tearDown(self):
        if self._lang is None:
            os.environ.pop("LANGUAGE", None)
        else:
            os.environ["LANGUAGE"] = self._lang
        from cutter_engine import i18n
        i18n.reset()

    def run_ext(self, *args, svg="sample.svg", window=None):
        fake = FakeTransport()
        ext = rizacut_send.SendToCutter()
        ext.connect = lambda notify: Cutter(fake, self.profile, notify=notify, poll_interval_s=0)
        ext.expected_profile = lambda: ext.with_chosen_mat(self.profile)
        ext.preview_available = lambda: window is not None
        if window is not None:
            ext.preview_window = window
        err = io.StringIO()
        out = io.BytesIO()
        with redirect_stderr(err):
            try:
                ext.run(list(args) + [data(svg)], output=out)
            except SystemExit:
                pass
        return fake, err.getvalue(), out.getvalue()


@unittest.skipIf(rizacut_send is None, "inkex not installed")
class ExtensionTests(ExtensionBase):
    def test_collect_paths_in_mm(self):
        svg = inkex.load_svg(data("sample.svg")).getroot()
        paths, report = rizacut_send.collect_paths(svg, selection_only=False)
        self.assertEqual(report.cut, 2)            # rect + circle
        self.assertEqual(report.no_stroke, 1)      # filled path
        self.assertEqual(report.text, 1)
        self.assertEqual(report.hidden, 1)
        rect = [p for p in paths if len(p) == 5][0]
        self.assertEqual([tuple(round(c, 3) for c in pt) for pt in rect],
                         [(20, 20), (80, 20), (80, 80), (20, 80), (20, 20)])

    def test_px_document_is_converted_to_mm(self):
        svg = inkex.load_svg(data("sample_px.svg")).getroot()
        paths, _ = rizacut_send.collect_paths(svg, selection_only=False)
        self.assertAlmostEqual(paths[0][0][0], 25.4, places=3)   # 96 px = 1 inch

    def test_cut_sends_hole_before_outline(self):
        fake, err, out = self.run_ext("--tab=cut", "--material=paper")
        stream = fake.all_bytes
        self.assertIn(b"TG3\x03", stream)
        self.assertIn(b"FX6,1\x03", stream)
        hole_start = stream.index(b"M800,1000\x03")   # circle starts at its top, (50, 40) mm
        outline_start = stream.index(b"M400,400\x03")
        self.assertLess(hole_start, outline_start)
        self.assertIn("Done.", err)
        self.assertIn("without an outline", err)
        self.assertEqual(out, b"", "the document must not be changed")

    def test_preview_sends_nothing(self):
        fake, err, _ = self.run_ext("--tab=cut", "--preview=true")
        self.assertEqual(fake.written, [])
        self.assertIn("Check only", err)
        self.assertIn("60.0 x 60.0 mm", err)

    def test_offsets_move_the_drawing(self):
        fake, _, _ = self.run_ext("--tab=cut", "--x_offset=5", "--y_offset=10")
        self.assertIn(b"M600,500\x03", fake.all_bytes)   # (25 mm, 30 mm) -> y-first SU

    def test_custom_settings(self):
        fake, _, _ = self.run_ext("--tab=advanced", "--custom=true", "--force=20",
                                  "--speed=3", "--depth=0", "--passes=2")
        stream = fake.all_bytes
        self.assertIn(b"FX20,1\x03", stream)
        self.assertIn(b"!3,1\x03", stream)
        self.assertNotIn(b"TF", stream)
        self.assertEqual(stream.count(b"M400,400\x03"), 2)

    def test_selection_only(self):
        fake, _, _ = self.run_ext("--tab=cut", "--id=hole")
        self.assertNotIn(b"M400,400\x03", fake.all_bytes)

    def test_preview_window_cancel_sends_nothing(self):
        calls = []

        def window(paths, mat_w, mat_h, cut_w, page, title, summary, notes, can_cut):
            calls.append((len(paths), round(mat_w, 1), round(mat_h, 1), cut_w, page, can_cut))
            return False

        fake, err, _ = self.run_ext("--tab=cut", window=window)
        self.assertEqual(calls, [(2, 203.2, 304.8, 203.0, (210.0, 297.0), True)])
        self.assertEqual(fake.written, [])
        self.assertIn("Canceled", err)

    def test_preview_window_cut_now(self):
        fake, err, _ = self.run_ext("--tab=cut",
                                    window=lambda *a, **k: True)
        self.assertIn(b"M400,400\x03", fake.all_bytes)
        self.assertIn("Done.", err)

    def test_preview_only_opens_window_without_cut_button(self):
        seen = {}

        def window(*a, can_cut):
            seen["can_cut"] = can_cut
            return True   # even if it said yes, preview-only must not cut

        fake, _, _ = self.run_ext("--tab=cut", "--preview=true", window=window)
        self.assertEqual(seen, {"can_cut": False})
        self.assertEqual(fake.written, [])

    def test_no_preview_when_turned_off(self):
        called = []
        fake, _, _ = self.run_ext("--tab=cut", "--show_preview=false",
                                  window=lambda *a, **k: called.append(1))
        self.assertEqual(called, [])
        self.assertIn(b"M400,400\x03", fake.all_bytes)

    def test_machine_info(self):
        _, err, _ = self.run_ext("--tab=machine", "--cutter_action=info")
        self.assertIn("Firmware: Portrait 3 V1.00", err)

    def test_calibrate_action(self):
        # "calibrate" is the old name of the test cut.
        for action in ("test", "calibrate"):
            fake, err, _ = self.run_ext("--tab=machine", "--cutter_action=" + action, "--material=oracal-651")
            self.assertIn("Square 3: force 10  (current settings)", err)
            self.assertIn("Square 5: force 14", err)
            self.assertIn(b"FX10,1\x03", fake.all_bytes)

    def test_unknown_cutter_action_shows_info(self):
        # Inkscape replays a remembered value even after the option was removed.
        _, err, _ = self.run_ext("--tab=machine", "--cutter_action=unload")
        self.assertIn("Firmware: Portrait 3 V1.00", err)

    def test_language_from_inkscape_preferences(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False) as f:
            f.write('<inkscape><group id="options"/><group id="ui" language="uk"/></inkscape>')
        try:
            self.assertEqual(rizacut_send.inkscape_ui_language(f.name), "uk")
        finally:
            os.unlink(f.name)
        self.assertIsNone(rizacut_send.inkscape_ui_language("/nonexistent/preferences.xml"))

    def test_out_of_bounds_is_refused(self):
        fake, err, _ = self.run_ext("--tab=cut", "--x_offset=190")
        self.assertIn("outside the cutting area", err)
        self.assertNotIn(b"M", b"".join(w for w in fake.written if w != gpgl.CMD_STATUS))

    def test_messages_in_ukrainian(self):
        os.environ["LANGUAGE"] = "uk"
        fake, err, _ = self.run_ext("--tab=cut", "--show_preview=false")
        self.assertIn("Готово.", err)
        self.assertIn("кнопку вивантаження", err)
        _, err, _ = self.run_ext("--tab=cut", "--x_offset=190")
        self.assertIn("поза зоною різання", err)

    def test_viewbox_origin_is_the_page_corner(self):
        svg = inkex.load_svg(data("sample_viewbox.svg")).getroot()
        paths, _ = rizacut_send.collect_paths(svg, selection_only=False)
        self.assertEqual([tuple(round(c, 3) for c in pt) for pt in paths[0]][0], (10, 10))

    def test_pen_stays_a_pen_with_custom_settings(self):
        fake, _, _ = self.run_ext("--tab=cut", "--material=pen", "--custom=true",
                                  "--force=5", "--depth=5", "--show_preview=false")
        stream = fake.all_bytes
        self.assertIn(b"FC0,1,1\x03FE0,1\x03FF0,0,1", stream)   # no blade offset
        self.assertNotIn(b"TF", stream)
        self.assertNotIn(b"FC18,1,1", stream)

    def test_unknown_material_falls_back_to_paper(self):
        # Inkscape replays a remembered material even after it was renamed.
        fake, err, _ = self.run_ext("--tab=cut", "--material=old-name", "--show_preview=false")
        self.assertIn(b"FX6,1\x03", fake.all_bytes)
        self.assertNotIn("Traceback", err)

if __name__ == "__main__":
    unittest.main()
