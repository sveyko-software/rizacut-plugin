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
        fake = FakeTransport(lambda d: b"1\x03" if d == gpgl.CMD_STATUS else b"")
        c = Cutter(fake, PORTRAIT_3, poll_interval_s=0)
        with self.assertRaises(CutterError):
            c.wait_ready(timeout_s=0.05)

    def test_unload_after_cut(self):
        fake, c = make()
        c.unload()
        self.assertIn(b"M0,0\x03", fake.written)
        self.assertNotIn(gpgl.CMD_INIT, fake.written)

    def test_standalone_unload_sets_up_first(self):
        fake, c = make()
        c.unload(standalone=True)
        stream = fake.all_bytes
        self.assertTrue(stream.startswith(gpgl.CMD_INIT))
        self.assertIn(b"TG3\x03", stream)
        self.assertNotIn(b"TF", stream)              # blade depth untouched
        self.assertLess(stream.index(b"Z6096,4060\x03"), stream.index(b"M0,0\x03"))


if __name__ == "__main__":
    unittest.main()
