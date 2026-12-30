"""Regression and interpretation checks for the follow-up experiment."""
import hashlib
import unittest

import numpy as np
from PIL import Image, ImageSequence

from taper_run import ROOT, MODES, SEEDS, project
from taper_score import (as_csv, check_pixels, load_tiles, policy, results,
                         reversals, track, velocity)


class Motion(unittest.TestCase):
    def test_limits(self):
        d = np.linspace(-2, 2, 1025)
        for mode in MODES[1:]:
            p = policy(mode, d)
            self.assertTrue(np.all(np.diff(p) >= 0))
            self.assertEqual(p[512], 0)
            self.assertLessEqual(p.max(), 2 if mode == "inset" else 1)
        self.assertEqual(policy("guard", d).max(), 0)
        self.assertGreater(np.diff(policy("glide", d)).min(), 0)
        self.assertTrue(np.all(policy("cap", d[d >= 1]) == 1))

    def test_loop_and_turns(self):
        y = np.array([0, 1, 1, 1, .5])[:, None]
        v = velocity(y)
        self.assertEqual(v[-1, 0], -.5)
        self.assertEqual(reversals(v, .01), 2)
        self.assertEqual(reversals(v*0, .01), 0)

    def test_a_missing_gap_has_no_position(self):
        tile = np.full((1, 8, 2), 255, dtype=np.uint8)
        tile[0, 2, 1] = 0
        w, y = track(tile, 0, 1)
        self.assertTrue(np.isnan(y[0, 0]))
        self.assertEqual(w[0, 0], 0)
        self.assertEqual(y[0, 1], 1)


class Comparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_tiles(ROOT/"taper.png")
        cls.rows = list(results(cls.data))
        cls.summary = {r["mode"]: r for r in cls.rows if r["test"] == "pooled"}

    def test_reproduce_publication(self):
        self.assertEqual((ROOT/"taper.nothing").read_text(), project(SEEDS[:2]))
        self.assertEqual(len(self.rows), 18*8)
        self.assertEqual(as_csv(self.rows), (ROOT/"taper.csv").read_text())
        self.assertEqual(hashlib.sha256((ROOT/"taper.png").read_bytes()).hexdigest(),
                         "744b1595aec05f032032d541b1bab39d04656e03692250567338bdd11585d89f")

    def test_original_loss_and_fixes(self):
        top = self.data[20, 0, :, :8, :, 3]
        np.testing.assert_array_equal((255-top).sum((1, 2))/255, [40]+[80]*7)
        self.assertEqual(self.summary["free"]["travel_pct"], "")
        self.assertEqual(self.summary["free"]["vanished"], 3)
        for mode in MODES[1:]:
            self.assertEqual(self.summary[mode]["lost"], 0)
            self.assertEqual(self.summary[mode]["top_touched"] == 0,
                             mode in ("guard", "inset"))

    def test_timing_and_resolution(self):
        cap, soft, glide = (self.summary[k] for k in ("cap", "soft", "glide"))
        self.assertEqual([r["below_010"] for r in (cap, soft, glide)], [6078, 1424, 2])
        self.assertGreater(glide["below_020"], soft["below_020"])
        self.assertEqual(glide["exact_stops"], 0)
        self.assertEqual(glide["reversals"], glide["reference_reversals"])
        for row in self.summary.values():
            self.assertEqual(row["reference_active"], 49829)

    def test_catch_corrupt_alpha(self):
        bad = self.data[:, 1].copy()
        bad[0, 3, 12, 7, 3] = 0
        with self.assertRaisesRegex(ValueError, "214, soft"):
            check_pixels(bad, 214)

    def test_gifs(self):
        for name in ("ease", "rim", "pauses"):
            with Image.open(ROOT/(name+".gif")) as im:
                self.assertEqual(im.info["loop"], 0)
                self.assertEqual(im.n_frames, 48)
                self.assertEqual(sum(frame.info["duration"] for frame in ImageSequence.Iterator(im)),
                                 2000)


if __name__ == "__main__":
    unittest.main()
