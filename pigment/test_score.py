"""Synthetic controls. Run with python3 -B -m unittest pigment.test_score."""

import io
import math
import unittest

import numpy as np
from PIL import Image

if __package__:
    from .score import masks, score, target
else:
    from score import masks, score, target


class TwoArcsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = target()
        cls.brush, cls.reserve = masks(1000, 1000)

    def test_blank_and_solid(self):
        for colour, missing, lost in [("white", 1, 0), ("black", 0, 1)]:
            with self.subTest(colour=colour):
                result = score(Image.new("RGB", (300, 300), colour))
                self.assertEqual((result["missing_paint"], result["lost_white"]),
                                 (missing, lost))

    def test_ideal_reference(self):
        self.assertEqual(self.reference.size, (1000, 1000))
        self.assertEqual(self.reference.mode, "RGB")
        result = score(self.reference)
        for row in [result, *result["sensitivity"].values()]:
            self.assertEqual((row["missing_paint"], row["lost_white"]), (0, 0))
            self.assertEqual(row["reserve_pixels"], 40 * 200)
        rgb = np.asarray(self.reference)
        np.testing.assert_array_equal(rgb, rgb[::-1])
        np.testing.assert_array_equal(rgb, rgb[:, ::-1])
        self.assertTrue(np.all(rgb[self.reserve] == 255))
        self.assertGreater(np.unique(rgb[:, :, 0]).size, 20)  # antialiased

    def test_known_sections_and_round_caps(self):
        # Eight units wide on both sides of a six-unit gap.
        expected = np.zeros(1000, dtype=bool)
        expected[390:470] = expected[530:610] = True
        np.testing.assert_array_equal(self.brush[500], expected)
        self.assertFalse(self.brush[139, 280])
        self.assertTrue(self.brush[140, 280])
        self.assertFalse(self.brush[141, 242])
        self.assertTrue(self.brush[180, 280])
        self.assertFalse(np.any(self.brush & self.reserve))

    def test_mask_area_against_independent_arc_length(self):
        # Integral of sqrt(64² + (120u)²) from -1/2 to 1/2.
        length = 0.5 * math.hypot(64, 60) + 64**2 / 120 * math.asinh(60 / 64)
        area = 2 * (8 * length + math.pi * 4**2)
        self.assertAlmostEqual(self.brush.sum() / 100, area, delta=area * 0.001)

    def test_bridge_can_increase_lost_white_without_missing_paint(self):
        filled = self.reference.copy()
        filled.paste("black", (430, 490, 570, 510))
        result = score(filled)
        self.assertEqual(result["missing_paint"], 0)
        self.assertEqual(result["covered_reserve_pixels"], 40 * 20)
        self.assertEqual(result["lost_white"], 0.1)

    def test_missing_one_arc_and_marks_outside_both_masks(self):
        single = self.reference.copy()
        single.paste("white", (500, 0, 1000, 1000))
        single.paste("black", (0, 0, 90, 90))
        result = score(single)
        self.assertEqual(result["missing_paint"], 0.5)
        self.assertEqual(result["lost_white"], 0)

        self.assertEqual(result["marked_outside_both"], 90 * 90 + int(
            ((np.asarray(self.reference)[:, :500, :].sum(axis=-1) <= 650) & ~self.brush[:, :500]).sum()))
        self.assertEqual(result["marked_pixels"], result["target_pixels"] // 2
                         + result["marked_outside_both"])

    def test_rectangular_canvas_has_no_stretch_or_recentring(self):
        for size, offset in [((1250, 1000), (125, 0)), ((1000, 1500), (0, 250))]:
            image = Image.new("RGB", size, "white")
            image.paste(self.reference, offset)
            result = score(image)
            self.assertEqual(result["missing_paint"], 0)
            self.assertEqual(result["reserve_pixels"], 8000)
            self.assertEqual(result["target_pixels"], int(self.brush.sum()))
            displaced = Image.new("RGB", size, "white")
            displaced.paste(self.reference, (offset[0] + 60, offset[1]))
            self.assertGreater(score(displaced)["missing_paint"], 0.4)

    def test_threshold_sensitivity_and_alpha(self):
        # 38 / 255 < 0.15 < 39 / 255. Fully transparent black is paper.
        for level, expected in [(217, 0), (216, 1)]:
            result = score(Image.new("L", (250, 250), level))
            self.assertEqual(result["threshold"], 0.15)
            self.assertEqual(result["lost_white"], expected)
            self.assertEqual(result["sensitivity"]["0.10"]["lost_white"], 1)
            self.assertEqual(result["sensitivity"]["0.20"]["lost_white"], 0)
        clear = score(Image.new("RGBA", (200, 200), (0, 0, 0, 0)))
        self.assertEqual(clear["missing_paint"], 1)
        self.assertEqual(clear["lost_white"], 0)

    def test_unresolved_reserve(self):
        with self.assertRaisesRegex(ValueError, "resolution"):
            score(Image.new("RGB", (10, 10)))

    def test_measured_blank_and_threshold(self):
        blank = (251, 250, 243)
        # 744 × 0.85 = 632.4. Summed RGB 632 counts as ink and 633 does not.
        for colour, expected in [(blank, 0), ((255, 255, 255), 0),
                                 ((211, 211, 211), 0), ((211, 211, 210), 1)]:
            image = Image.new("RGB", (100, 100), colour)
            result = score(image, blank_rgb=blank)
            self.assertEqual(result["blank_rgb"], list(blank))
            self.assertEqual(result["lost_white"], expected)
            self.assertEqual(result["missing_paint"], 1 - expected)
        self.assertEqual(score(image)["blank_rgb"], [255, 255, 255])
        pale = Image.new("RGB", (100, 100), (211, 211, 211))
        data = io.BytesIO()
        pale.save(data, format="PNG")
        self.assertEqual(score(data, blank)["lost_white"], 0)
        self.assertEqual(score(pale)["lost_white"], 1)

    def test_composite_over_given_blank(self):
        # Partial black over a dark blank distinguishes compositing over white.
        translucent = Image.new("RGBA", (100, 100), (0, 0, 0, 40))
        result = score(translucent, (100, 100, 100))
        self.assertEqual(result["lost_white"], 1)
        self.assertEqual(result["sensitivity"]["0.10"]["lost_white"], 1)
        self.assertEqual(result["sensitivity"]["0.20"]["lost_white"], 0)
        white = Image.new("RGB", (100, 100), "white")
        self.assertEqual(score(white, (100, 100, 100))["lost_white"], 0)

    def test_invalid_blank(self):
        for blank in [(0, 0, 0), (0, 0), (-1, 2, 3), (256, 2, 3), (0.5, 2, 3)]:
            with self.assertRaisesRegex(ValueError, "blank_rgb"):
                score(self.reference, blank)


if __name__ == "__main__":
    unittest.main()
