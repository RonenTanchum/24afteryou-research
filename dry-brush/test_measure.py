"""Checks for analytic predictions, native controls, stored data and loops."""
import hashlib
import unittest

import numpy as np
from PIL import Image, ImageSequence

from measure import (CASES, ROOT, as_csv, centres, field, ideal_plane, margin_rows,
                     measurements, predict, read_strip, tiles, verify)
from scene import MARGIN, probe


class Reference(unittest.TestCase):
    def test_field(self):
        d = np.stack([field(t) for t in range(48)])
        np.testing.assert_array_equal(field(48), d[0])
        self.assertFalse(np.array_equal(field(12, 215), d[12]))
        self.assertTrue((np.abs(d) <= 2).all())
        self.assertTrue((d*16 == np.round(d*16)).all())

    def test_step(self):
        d = np.repeat([-2, 2], 40)
        expected = [(2400, 160), (2240, 80), (2400, 160), (1800, 120)]
        self.assertEqual([predict(case, d) for case in CASES], expected)
        for case in ("bare", "padded"):
            positions = centres(ideal_plane(case, d))
            np.testing.assert_array_equal(positions[:, [0, 79]], [[12, 8], [23, 19]])

    def test_half_pixel(self):
        for sign in (-1, 1):
            d = np.full(80, .5*sign)
            for case, total, edge in [("bare", 2360, 120), ("padded", 2400, 160)]:
                plane = ideal_plane(case, d)
                self.assertEqual(plane.sum(), total)
                self.assertEqual(plane[[0, -1]].sum(), edge)
                np.testing.assert_array_equal(centres(plane), np.array([[10], [21]])-d)


class Publication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frames = read_strip(ROOT/"evidence.png")

    def test_source_and_records(self):
        self.assertEqual((ROOT/"probe.nothing").read_text(), probe())
        rows = list(measurements(self.frames))
        self.assertEqual(len(rows), 200)
        self.assertEqual(as_csv(rows), (ROOT/"metrics.csv").read_text())
        self.assertEqual(hashlib.sha256(self.frames.tobytes()).hexdigest(),
                         "834045acb6441d74d77bad8d847642d2424193afe83555d32e51bafabf68f334")

    def test_step_rgba(self):
        still, bare, padded, matte = tiles(self.frames[53])
        np.testing.assert_array_equal((still[..., 3].sum(), bare[..., 3].sum(),
                                       padded[..., 3].sum()), np.array([2400, 2240, 2400])*255)
        self.assertEqual(np.count_nonzero(matte[..., 3] == 128), 1200)
        self.assertEqual(np.count_nonzero(matte[..., 3] == 255), 1200)
        np.testing.assert_array_equal(centres(bare[..., 3])[:, [0, -1]], [[12, 8], [23, 19]])

    def test_detect_mismatched_seek(self):
        bad = self.frames.copy()
        bad[51, 10, 110, 0] ^= 1
        with self.assertRaisesRegex(ValueError, "backward"):
            verify(bad)

    def test_detect_mask_leak(self):
        bad = self.frames.copy()
        bad[7, 0, 0, 3] = 1
        with self.assertRaisesRegex(ValueError, "Mask leak"):
            verify(bad)

    def test_detect_edge_loss(self):
        bad = self.frames.copy()
        bad[7, 8, 200, 3] = 254
        with self.assertRaisesRegex(ValueError, "Padded edge"):
            verify(bad)

    def test_margin_loss(self):
        self.assertEqual((ROOT/"margin.nothing").read_text(), probe(**MARGIN))
        raw = read_strip(ROOT/"margin.png", 49)
        rows = list(margin_rows(raw))
        self.assertEqual(as_csv(rows), (ROOT/"margin.csv").read_text())
        self.assertEqual(hashlib.sha256(raw.tobytes()).hexdigest(),
                         "6fa1b4590eaa45b78842f2fb3705ad364b4520d153a0bd5f59d15f41505b0ae4")
        for i, edge, white, total in ((0, 160, 80, 2400), (12, 120, 80, 2400),
                                      (20, 160, 40, 2440)):
            observed = [float(rows[i][k]) for k in ("edge_sum", "reserve", "alpha_sum")]
            self.assertEqual(observed, [edge, white, total])

    def test_loops(self):
        for name in ("probe.gif", "brush.gif", "margin.gif"):
            with Image.open(ROOT/name) as loop:
                self.assertEqual(loop.n_frames, 48)
                self.assertEqual(loop.info["loop"], 0)
                hashes, elapsed = set(), 0
                for frame in ImageSequence.Iterator(loop):
                    elapsed += frame.info["duration"]
                    rgb = frame.convert("RGB")
                    self.assertEqual(rgb.getpixel((0, 0)), (255, 255, 255))
                    hashes.add(hashlib.sha256(rgb.tobytes()).digest())
                self.assertEqual(elapsed, 2000)
                self.assertEqual(len(hashes), 48)


if __name__ == "__main__":
    unittest.main()
