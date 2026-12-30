"""Edge cases for the exploratory gap measurement."""
import unittest
import numpy as np
if __package__:
    from .report import HERE, SIZE, masks, midline_gap, rows, csv_text
else:
    from report import HERE, SIZE, masks, midline_gap, rows, csv_text


class GapTests(unittest.TestCase):
    def test_target_and_empty_side(self):
        arc, _ = masks(*SIZE)
        self.assertEqual(midline_gap(arc), 44)
        arc[:, :SIZE[0] // 2] = False
        self.assertIsNone(midline_gap(arc))
        self.assertIsNone(midline_gap(np.zeros_like(arc)))

    def test_bridge_and_noisy_mark(self):
        line = np.zeros((3, 10), dtype=bool)
        line[1, [1, 2, 8]] = True
        self.assertEqual(midline_gap(line), 5)
        line[1, 4] = True
        self.assertEqual(midline_gap(line), 3)
        line[1, 5] = True
        self.assertEqual(midline_gap(line), 0)

    def test_published_ledger_and_all_canvases(self):
        records = list(rows())
        self.assertEqual(len(records), 8)
        self.assertEqual((HERE / "results.csv").read_text(), csv_text(records))
        for record in records:
            hits = record["left_arc_hits"] + record["right_arc_hits"]
            self.assertEqual(hits + record["missed_pixels"], 66160)
            self.assertEqual(record["reserve_pixels"], 4350)
        first_control, second_control = records[-2:]
        self.assertEqual(first_control["marked_pixels"], records[2]["marked_pixels"])
        self.assertIsNone(second_control["midline_gap_px"])

    def test_grid_parity(self):
        with self.assertRaises(ValueError):
            midline_gap(np.zeros((4, 6), dtype=bool))


if __name__ == "__main__":
    unittest.main()
