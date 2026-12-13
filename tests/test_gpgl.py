import unittest

from cutter_engine import gpgl
from cutter_engine.gpgl import CutSettings
from cutter_engine.profiles import PORTRAIT_3, PORTRAIT_4, profile_for_product_id, profile_from_firmware
from cutter_engine.transport import parse_device_path


class UnitsAndEncoding(unittest.TestCase):
    def test_su(self):
        self.assertEqual(gpgl.su(1), 20)
        self.assertEqual(gpgl.su(10.02), 200)
        self.assertEqual(gpgl.su(304.8), 6096)

    def test_encode(self):
        self.assertEqual(gpgl.encode(["FG", "TG3"]), b"FG\x03TG3\x03")

    def test_path_commands_are_y_first_and_deduplicated(self):
        cmds = gpgl.path_commands([[(1, 2), (1, 2), (3, 2)], [(5, 5)]])
        self.assertEqual(cmds, ["M40,20", "D40,60"])

    def test_chunks_cut_after_etx_and_respect_size(self):
        data = gpgl.encode(["D%d,%d" % (i, i) for i in range(2000)])
        pieces = list(gpgl.chunks(data, 1024))
        self.assertEqual(b"".join(pieces), data)
        for p in pieces:
            self.assertLessEqual(len(p), 1024)
            self.assertTrue(p.endswith(gpgl.ETX))

    def test_oversized_command_is_sent_whole(self):
        data = b"X" * 1500 + gpgl.ETX + b"FG" + gpgl.ETX
        pieces = list(gpgl.chunks(data, 1024))
        self.assertEqual(pieces[0], b"X" * 1500 + gpgl.ETX)
        self.assertEqual(b"".join(pieces), data)

    def test_parse_status(self):
        self.assertEqual(gpgl.parse_status(b"0\x03"), "ready")
        self.assertEqual(gpgl.parse_status(b"    1\x03"), "moving")
        self.assertEqual(gpgl.parse_status(b"2\x03"), "unloaded")
        self.assertEqual(gpgl.parse_status(b""), "no reply")


class SetupCommands(unittest.TestCase):
    def test_portrait3_blade_sequence(self):
        cmds = gpgl.setup_commands(PORTRAIT_3, CutSettings(force=14, speed=8, depth=3), 304.8)
        self.assertEqual(cmds, [
            "TG3", "FN0", "TB50,0", "\\0,0", "Z6096,4060", "FX14,1", "TJ0", "!8,1",
            "FC0,1,1", "FE0,1", "FF1,0,1", "FF1,1,1", "FX14,1", "TJ3", "FC18,1,1", "TF3,1"])

    def test_portrait4_uses_its_mat_and_width(self):
        cmds = gpgl.setup_commands(PORTRAIT_4, CutSettings(force=10, speed=5, depth=None), 304.8)
        self.assertEqual(cmds[0], "TG11")
        self.assertIn("Z6096,4320", cmds)
        self.assertFalse(any(c.startswith("TF") for c in cmds))

    def test_pen_has_no_offset_or_depth(self):
        cmds = gpgl.setup_commands(PORTRAIT_3, CutSettings(force=12, speed=8, depth=5, pen=True), 304.8)
        self.assertIn("FC0,1,1", cmds)
        self.assertEqual(cmds.count("FF0,0,1"), 2)
        self.assertFalse(any(c.startswith("TF") for c in cmds))

    def test_values_are_clamped(self):
        cmds = gpgl.setup_commands(PORTRAIT_3, CutSettings(force=99, speed=0, depth=42), 304.8)
        self.assertIn("FX33,1", cmds)
        self.assertIn("!1,1", cmds)
        self.assertIn("TF10,1", cmds)


class Profiles(unittest.TestCase):
    def test_lookup_by_product_id(self):
        self.assertIs(profile_for_product_id(0x113A), PORTRAIT_3)
        self.assertIs(profile_for_product_id(0x113F), PORTRAIT_4)
        self.assertIsNone(profile_for_product_id(0x1234))

    def test_lookup_by_firmware(self):
        self.assertIs(profile_from_firmware("Portrait 3 V1.10"), PORTRAIT_3)
        self.assertIs(profile_from_firmware("Portrait 4 V1.05"), PORTRAIT_4)
        self.assertIsNone(profile_from_firmware("CAMEO 4"))

    def test_parse_device_path(self):
        d = parse_device_path(r"\\?\usb#vid_0b4d&pid_113a#5&2d1c0f&0&2#{28d78fad-5a12-11d1-ae5b-0000f803a8c2}")
        self.assertEqual((d.vendor_id, d.product_id), (0x0B4D, 0x113A))


if __name__ == "__main__":
    unittest.main()
