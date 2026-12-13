import unittest

from cutter_engine.geometry import bbox_all, is_closed, order_for_cutting, translate


def square(x, y, s):
    return [(x, y), (x + s, y), (x + s, y + s), (x, y + s), (x, y)]


class Ordering(unittest.TestCase):
    def test_inner_shapes_first(self):
        outer = square(0, 0, 100)
        inner = square(40, 40, 10)
        innermost = square(42, 42, 2)
        order = order_for_cutting([outer, inner, innermost])
        self.assertEqual(order, [innermost, inner, outer])

    def test_nearest_next_within_same_level(self):
        far = square(150, 150, 10)
        near = square(5, 5, 10)
        mid = square(60, 60, 10)
        self.assertEqual(order_for_cutting([far, mid, near]), [near, mid, far])

    def test_open_path_may_be_reversed(self):
        line = [(100, 0), (0, 0)]
        self.assertEqual(order_for_cutting([line]), [[(0, 0), (100, 0)]])

    def test_open_path_does_not_contain_others(self):
        frame = [(0, 0), (100, 0), (100, 100)]       # open, so not "around" anything
        small = square(50, 10, 5)
        order = order_for_cutting([small, frame])
        self.assertEqual(len(order), 2)

    def test_helpers(self):
        self.assertTrue(is_closed(square(0, 0, 1)))
        self.assertFalse(is_closed([(0, 0), (1, 1)]))
        self.assertEqual(bbox_all([square(1, 2, 3), square(10, 0, 1)]), (1, 0, 11, 5))
        self.assertEqual(translate([[(1, 1)]], 2, 3), [[(3, 4)]])


if __name__ == "__main__":
    unittest.main()


class OvercutTests(unittest.TestCase):
    def test_closed_square_gets_overcut(self):
        from cutter_engine.geometry import add_overcut
        sq = [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]
        out = add_overcut([sq], 0.5)[0]
        self.assertEqual(out[:5], sq)
        self.assertAlmostEqual(out[-1][0], 0.5)
        self.assertAlmostEqual(out[-1][1], 0.0)

    def test_overcut_spans_short_segments(self):
        from cutter_engine.geometry import add_overcut
        p = [(0, 0), (0.3, 0), (0.3, 5), (0, 0)]
        out = add_overcut([p], 1.0)[0]
        self.assertEqual(out[4], (0.3, 0))
        self.assertAlmostEqual(out[-1][1], 0.7)

    def test_open_path_unchanged(self):
        from cutter_engine.geometry import add_overcut
        line = [(0, 0), (10, 0)]
        self.assertEqual(add_overcut([line], 1.0), [line])
