"""Run from the root with python3 -B -m unittest painter.test_reload."""

import math
import random
import unittest
from collections import defaultdict

if __package__:
    from .reload import TURN, arch, split_by_load
else:
    from reload import TURN, arch, split_by_load


def length(points):
    return math.fsum(abs(b - a) for a, b in zip(points, points[1:]))


class ReloadTests(unittest.TestCase):
    def test_retrace_follows_both_corners(self):
        parts = list(split_by_load([TURN], 50, 10))
        self.assertEqual([(p.load, p.start_mm, p.end_mm) for p in parts],
                         [(1, 0, 50), (2, 40, 90), (3, 80, 120)])
        self.assertEqual([p.points for p in parts], [
            (0, 45, 45 + 5j),
            (40, 45, 45 + 40j, 50 + 40j),
            (45 + 35j, 45 + 40j, 80 + 40j),
        ])
        self.assertEqual(sum(length(p.points) for p in parts), 140)

    def test_curve_distance_without_using_control_polygon(self):
        # For this cubic only, |B'(t)| = 60 (1 - 2t + 2t²). Integral = 40.
        self.assertEqual(length([0, 20j, 20 + 20j, 20]), 60)
        self.assertEqual(abs(arch(1) - arch(0)), 20)
        curve = [arch(i / 2048) for i in range(2049)]
        self.assertAlmostEqual(length(curve), 40, places=5)
        self.assertEqual(len(list(split_by_load([curve], 50))), 1)
        first, second = split_by_load([curve + [40]], 50)
        self.assertAlmostEqual(first.points[-1].real, 30, places=5)
        self.assertEqual(first.points[-1].imag, 0)
        self.assertEqual(first.points[-1], second.points[0])
        self.assertAlmostEqual(length(second.points), 10, places=5)

    def test_no_charge_for_lifts_or_travel_between_paths(self):
        parts = list(split_by_load([[0, 30], [900, 950]], 50, 5))
        self.assertEqual([(p.load, p.stroke, p.points) for p in parts],
                         [(1, 0, (0, 30)), (1, 1, (900, 920)), (2, 1, (915, 950))])

    def test_no_overlap_between_distinct_strokes(self):
        parts = list(split_by_load([[0, 45], [45, 65]], 50, 10))
        self.assertEqual([(p.load, p.points) for p in parts], [(1, (0, 45)), (2, (45, 65))])

    def test_exact_finish_and_zero_length_paths(self):
        self.assertEqual(list(split_by_load([[], [2], [3, 3]], 50)), [])
        parts = list(split_by_load([[0, 50, 50, 90], [], [5, 5]], 50, 10))
        self.assertEqual([p.points for p in parts], [(0, 50), (40, 50, 90)])
        self.assertEqual([p.load for p in parts], [1, 2])

    def test_spacing_of_samples_does_not_set_the_breaks(self):
        for path in ([100, 0], [100, 98, 98, 91, 28, 0]):
            parts = list(split_by_load([path], 40, 10))
            self.assertEqual([(p.points[0], p.points[-1]) for p in parts],
                             [(100, 60), (70, 30), (40, 0)])

    def test_invalid_inputs(self):
        for cap, overlap in [(0, 0), (10, -1), (10, 10), (10, 12),
                             (math.inf, 0), (10, math.nan)]:
            with self.assertRaises(ValueError):
                list(split_by_load([[0, 9]], cap, overlap))
        for point in (math.nan, math.inf, complex(0, math.inf)):
            with self.assertRaises(ValueError):
                list(split_by_load([[0, point]], 10))

    def test_conservation_on_100_deterministic_cases(self):
        rng = random.Random(24)
        for _ in range(100):
            paths = [[complex(rng.random(), rng.random()) * 20 for _ in range(5)]
                     for _ in range(3)]
            cap = rng.uniform(12, 35)
            overlap = rng.uniform(0, cap / 2)
            parts = list(split_by_load(paths, cap, overlap))
            spent = defaultdict(float)
            previous = {}
            for p in parts:
                spent[p.load] += length(p.points)
                self.assertLessEqual(spent[p.load], cap + 1e-8)
                self.assertAlmostEqual(length(p.points), p.end_mm - p.start_mm)
                if p.stroke in previous:
                    self.assertAlmostEqual(p.start_mm, previous[p.stroke].end_mm - overlap)
                    self.assertEqual(p.load, previous[p.stroke].load + 1)
                else:
                    self.assertEqual(p.start_mm, 0)
                previous[p.stroke] = p
            self.assertEqual([previous[i].points[-1] for i in range(3)],
                             [path[-1] for path in paths])
            self.assertAlmostEqual(sum(spent.values()), sum(map(length, paths))
                                   + overlap * (len(parts) - len(paths)))


if __name__ == "__main__":
    unittest.main()
