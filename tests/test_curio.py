"""The experimental Curio profile: its commands, mats, log and dialog."""

import os
import tempfile
import unittest
from unittest import mock

from cutter_engine import gpgl, joblog
from cutter_engine.cutter import Cutter, CutterError
from cutter_engine.gpgl import CutSettings
from cutter_engine.profiles import CURIO, PORTRAIT_3, profile_for_product_id, profile_from_firmware
from cutter_engine.shapes import calibration_squares, test_square
from cutter_engine.transport import FakeTransport, TransportError
from tests import test_extension

BLADE = CutSettings(force=6, speed=8, depth=5)


def curio_reply(data):
    return b"Curio V1.10\x03" if data == b"FG\x03" else (b"0\x03" if data == gpgl.CMD_STATUS else b"")


class CurioCommands(unittest.TestCase):
    def test_setup_sequence(self):
        self.assertEqual(gpgl.setup_commands(CURIO, BLADE, CURIO.mat_length_mm), [
            "TG1", "FN0", "TB50,0", "\\0,0", "Z3048,4318", "FW300", "J1", "!8", "FX6", "FC18",
            "FY1", "FN0", "TB50,0",
            "\\0,0", "Z3048,4318", "L0", "FE0,0", "FF0,0,0"])

    def test_pen_has_no_blade_offset(self):
        cmds = gpgl.setup_commands(CURIO, CutSettings(force=12, speed=8, depth=None, pen=True), 152.4)
        self.assertIn("FC0", cmds)

    def test_speed_is_limited_to_10(self):
        cmds = gpgl.setup_commands(CURIO, CutSettings(force=6, speed=30, depth=5), 152.4)
        self.assertIn("!10", cmds)

    def test_whole_job_has_no_tool_numbers_or_depth(self):
        fake = FakeTransport(curio_reply)
        groups = [(p, f, d) for (p, f), d in zip(calibration_squares([4, 6]), (5, 7))]
        Cutter(fake, CURIO, poll_interval_s=0).cut_with_forces(groups, BLADE)
        cmds = fake.all_bytes.replace(gpgl.CMD_INIT, b"").replace(gpgl.CMD_STATUS, b"").split(gpgl.ETX)
        self.assertIn(b"FX4", cmds)
        self.assertEqual(cmds[-2], b"H")
        for c in cmds:
            self.assertFalse(c.startswith((b"TF", b"TJ")), c)
            self.assertFalse(c.startswith((b"FX", b"!", b"FC")) and b"," in c, c)

    def test_drawing_beyond_the_small_mat_is_refused(self):
        path = [[(10, 10), (10, 200)]]
        fake = FakeTransport(curio_reply)
        with self.assertRaises(CutterError):
            Cutter(fake, CURIO, poll_interval_s=0).cut(path, BLADE)
        self.assertEqual(fake.written, [])
        Cutter(fake, CURIO.with_mat("8.5x12"), poll_interval_s=0).cut(path, BLADE)
        self.assertIn(b"TG2\x03", fake.all_bytes)
        self.assertIn(b"Z6096,4318\x03", fake.all_bytes)


class MatEdge(unittest.TestCase):
    def test_drawing_as_large_as_the_mat_is_accepted(self):
        # Inches converted to mm are not exact: 6 in is 152.39999999999998 mm.
        frame = [[(0, 0), (215.9, 0), (215.9, 152.4), (0, 152.4), (0, 0)]]
        fake = FakeTransport(curio_reply)
        Cutter(fake, CURIO, poll_interval_s=0).cut(frame, CutSettings(force=5, speed=5, depth=None, pen=True))
        self.assertIn(b"D3048,4318\x03", fake.all_bytes)

    def test_beyond_the_edge_is_still_refused(self):
        with self.assertRaises(CutterError):
            Cutter(FakeTransport(curio_reply), CURIO, poll_interval_s=0).cut(
                [[(10, 10), (10, 152.5)]], BLADE)


class CurioProfile(unittest.TestCase):
    def test_lookup(self):
        self.assertIs(profile_for_product_id(0x112C), CURIO)
        self.assertIs(profile_from_firmware("Curio V1.10"), CURIO)
        self.assertIsNone(profile_from_firmware("CURIO 2 V1.00"))

    def test_mats(self):
        self.assertAlmostEqual(CURIO.with_mat("8.5x12").mat_length_mm, 304.8)
        self.assertEqual(CURIO.with_mat("8.5x6"), CURIO)
        self.assertIs(CURIO.with_mat("other"), CURIO)
        self.assertIs(PORTRAIT_3.with_mat("8.5x12"), PORTRAIT_3)

    def test_larger_mat_is_not_a_model_mismatch(self):
        messages = []
        c = Cutter(FakeTransport(curio_reply), CURIO.with_mat("8.5x12"), notify=messages.append,
                   poll_interval_s=0)
        c.setup(BLADE)
        self.assertEqual(messages, [])


class PortraitUnchanged(unittest.TestCase):
    def test_whole_job_is_byte_identical_to_1_0_0(self):
        fake = FakeTransport()
        Cutter(fake, PORTRAIT_3, poll_interval_s=0).cut(
            test_square(), CutSettings(force=6, speed=8, depth=5))
        sent = b"".join(w for w in fake.written if w != gpgl.CMD_STATUS)
        with open(os.path.join(test_extension.HERE, "data", "portrait3-job-1.0.0.bin"), "rb") as f:
            self.assertEqual(sent, f.read())


class JobLog(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name

    def read(self, path):
        with open(path, encoding="utf-8") as f:
            return f.read()

    def test_logs_commands_and_replies(self):
        fake = FakeTransport(curio_reply)
        transport, path = joblog.start(fake, CURIO.name, folder=self.dir)
        with Cutter(transport, CURIO, poll_interval_s=0) as c:
            c.cut(test_square(), BLADE)
        text = self.read(path)
        self.assertIn("Silhouette Curio", text)
        self.assertIn("> TG1 | FN0", text)
        self.assertIn("< Curio V1.10", text)
        self.assertIn("< status 0", text)
        self.assertIn("> H |", text)

    def test_repeated_status_is_logged_once(self):
        transport, path = joblog.start(FakeTransport(curio_reply), "x", folder=self.dir)
        for _ in range(5):
            transport.write(gpgl.CMD_STATUS)
            transport.read()
        transport.close()
        self.assertEqual(self.read(path).count("status 0"), 1)

    def test_errors_are_logged_and_passed_on(self):
        def fail(_data):
            raise TransportError("unplugged")
        transport, path = joblog.start(FakeTransport(fail), "x", folder=self.dir)
        with self.assertRaises(TransportError):
            transport.write(b"FG\x03")
        transport.close()
        self.assertIn("write failed: unplugged", self.read(path))

    def test_missing_temp_folder_means_no_log(self):
        fake = FakeTransport()
        with mock.patch("tempfile.gettempdir", side_effect=FileNotFoundError):
            self.assertEqual(joblog.start(fake, "x"), (fake, None))

    def test_no_writable_folder_means_no_log(self):
        fake = FakeTransport()
        self.assertEqual(joblog.start(fake, "x", folder=os.path.join(self.dir, "missing")), (fake, None))


@unittest.skipIf(test_extension.rizacut_send is None, "inkex not installed")
class CurioDialog(test_extension.ExtensionBase):
    profile = CURIO

    def test_info_says_experimental(self):
        _, err, _ = self.run_ext("--tab=machine", "--cutter_action=info", "--curio_mat=8.5x12")
        self.assertIn("Silhouette Curio", err)
        self.assertIn("mat 8.5 x 12 in", err)
        self.assertIn("Experimental:", err)

    def test_cut_uses_the_chosen_mat_and_limits_speed(self):
        fake, err, _ = self.run_ext("--tab=cut", "--curio_mat=8.5x12", "--custom=true",
                                    "--force=5", "--speed=30", "--depth=4")
        self.assertIn(b"TG2\x03", fake.all_bytes)
        self.assertIn(b"!10\x03", fake.all_bytes)
        self.assertIn("Experimental:", err)

    def test_blade_text_does_not_mention_the_autoblade(self):
        _, err, _ = self.run_ext("--tab=cut", "--preview=true")
        self.assertIn("Turn the blade to 5 before cutting.", err)
        self.assertNotIn("AutoBlade", err)


if __name__ == "__main__":
    unittest.main()
