import unittest

from cutter_engine import gpgl
from cutter_engine.cutter import Cutter, CutterError
from cutter_engine.gpgl import CutSettings
from cutter_engine.profiles import PORTRAIT_3
from cutter_engine.shapes import test_square
from cutter_engine.transport import FakeTransport

PAPER = CutSettings(force=14, speed=8, depth=3)


def make(responder=None):
    fake = FakeTransport(responder)
    return fake, Cutter(fake, PORTRAIT_3, poll_interval_s=0)


class CutJob(unittest.TestCase):
    def test_full_job_order(self):
        fake, c = make()
        c.cut(test_square(), PAPER)
        stream = fake.all_bytes
        self.assertTrue(stream.startswith(gpgl.CMD_INIT + b"FG\x03TG3\x03"))
        setup_end = stream.index(b"TF3,1\x03")
        first_move = stream.index(b"M520,280\x03")
        square = stream.index(b"M200,200\x03")
        self.assertLess(setup_end, first_move)
        self.assertLess(first_move, square, "triangle must be cut before the square")
        self.assertTrue(stream.endswith(gpgl.CMD_STATUS))
        self.assertIn(b"M800,0\x03", stream)

    def test_waits_for_ready_after_each_chunk(self):
        fake, c = make()
        long_path = [[(x * 0.5, 50.0 + (x % 2)) for x in range(400)]]
        c.cut(long_path, PAPER)
        writes = fake.written
        for i, w in enumerate(writes):
            if w.startswith(b"D") or w.startswith(b"M"):
                self.assertLessEqual(len(w), gpgl.CHUNK_SIZE)
                self.assertEqual(writes[i + 1], gpgl.CMD_STATUS)

    def test_passes_repeat_paths(self):
        fake, c = make()
        c.cut(test_square(), CutSettings(force=14, speed=8, depth=3, passes=2))
        self.assertEqual(fake.all_bytes.count(b"M200,200\x03"), 2)

    def test_rejects_points_outside_cutting_area(self):
        fake, c = make()
        with self.assertRaises(CutterError):
            c.cut([[(10, 10), (210, 10)]], PAPER)   # Portrait 3 is 203 mm wide
        self.assertEqual(fake.written, [])

    def test_rejects_empty_job(self):
        _, c = make()
        with self.assertRaises(CutterError):
            c.cut([[(1, 1)]], PAPER)

    def test_waits_while_moving_and_asks_to_load(self):
        replies = iter([b"2\x03", b"1\x03", b"0\x03"])
        messages = []

        def responder(data):
            if data == gpgl.CMD_STATUS:
                return next(replies, b"0\x03")
            if data == b"FG\x03":
                return b"Portrait 3 V1.00\x03"
            return b""

        fake = FakeTransport(responder)
        c = Cutter(fake, PORTRAIT_3, notify=messages.append, poll_interval_s=0)
        c.wait_ready()
        self.assertEqual(messages, ["Load the cutting mat into the cutter..."])

    def test_timeout_when_never_ready(self):
        fake = FakeTransport(lambda d: b"")          # no reply at all
        c = Cutter(fake, PORTRAIT_3, poll_interval_s=0)
        with self.assertRaises(CutterError):
            c.wait_ready(timeout_s=0.05)

    def test_long_moves_do_not_time_out(self):
        # A slow chunk keeps the cutter "moving" longer than timeout_s.
        replies = iter([b"1\x03"] * 5 + [b"0\x03"])
        fake = FakeTransport(lambda d: next(replies) if d == gpgl.CMD_STATUS else b"")
        c = Cutter(fake, PORTRAIT_3, poll_interval_s=0.02)
        c.wait_ready(timeout_s=0.03)               # 5 x 0.02 s moving > 0.03 s

    def test_busy_timeout_when_always_moving(self):
        fake = FakeTransport(lambda d: b"1\x03" if d == gpgl.CMD_STATUS else b"")
        c = Cutter(fake, PORTRAIT_3, poll_interval_s=0)
        with self.assertRaises(CutterError):
            c.wait_ready(timeout_s=0.01, busy_timeout_s=0.05)

    def test_no_mat_stops_at_once_when_not_waiting(self):
        fake = FakeTransport(lambda d: b"2\x03" if d == gpgl.CMD_STATUS else b"")
        c = Cutter(fake, PORTRAIT_3, poll_interval_s=0)
        c.wait_for_mat = False
        with self.assertRaisesRegex(CutterError, "No mat is loaded"):
            c.wait_ready(timeout_s=5)


if __name__ == "__main__":
    unittest.main()


class CalibrationTests(unittest.TestCase):
    def test_forces_around_base(self):
        from cutter_engine.shapes import calibration_forces
        self.assertEqual(calibration_forces(10), [6, 8, 10, 12, 14])
        self.assertEqual(calibration_forces(2), [2, 4, 6, 8, 10])
        self.assertEqual(calibration_forces(33), [25, 27, 29, 31, 33])
        self.assertEqual(calibration_forces(4), [2, 4, 6, 8, 10])
        self.assertEqual(calibration_forces(32), [24, 26, 28, 30, 32])

    def test_one_setup_force_changes_between_squares(self):
        from cutter_engine.shapes import calibration_squares
        fake, c = make()
        c.cut_with_forces(calibration_squares([6, 8, 10]), gpgl.CutSettings(force=10, speed=8, depth=1))
        stream = fake.all_bytes
        self.assertEqual(stream.count(gpgl.CMD_INIT), 1)
        i6, i8, i10 = (stream.index(b"FX%d,1\x03" % f, stream.index(b"TF")) for f in (6, 8, 10))
        self.assertLess(i6, i8)
        self.assertLess(i8, i10)


class OvercutInCutTests(unittest.TestCase):
    def test_cut_adds_overcut_but_not_for_pen(self):
        sq = [(10, 10), (20, 10), (20, 20), (10, 20), (10, 10)]
        fake, c = make()
        c.cut([sq], CutSettings(force=10, speed=8, depth=1, overcut_mm=1.0))
        self.assertIn(b"D200,220\x03", fake.all_bytes)      # 1 mm past the start (y-first)
        fake, c = make()
        c.cut([sq], CutSettings(force=10, speed=8, depth=None, pen=True, overcut_mm=1.0))
        self.assertNotIn(b"D200,220\x03", fake.all_bytes)


class DepthStepTests(unittest.TestCase):
    def test_depth_changes_between_squares(self):
        from cutter_engine.shapes import calibration_squares
        fake, c = make()
        sq = calibration_squares([10, 18, 18])
        groups = [(sq[0][0], 10, 2), (sq[1][0], 18, 2), (sq[2][0], 18, 3)]
        c.cut_with_forces(groups, gpgl.CutSettings(force=10, speed=5, depth=1))
        stream = fake.all_bytes
        self.assertEqual(stream.count(b"FY1\x03"), 2)          # 1 -> 2, 2 -> 3
        self.assertLess(stream.index(b"TF2,1\x03"), stream.index(b"TF3,1\x03"))
