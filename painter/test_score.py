"""Run from the repository root with python3 -B -m unittest discover -s painter."""

import json
import unittest
from pathlib import Path

if __package__:
    from .score import score
else:
    from score import score


EXAMPLE = json.loads(Path(__file__).with_name("example.json").read_text(encoding="utf-8"))


class TestPair(unittest.TestCase):
    def test_bridge_closes_the_gap(self):
        s = score(EXAMPLE)
        self.assertEqual(s["status"], "ok")
        self.assertEqual(s["matched"], {"target": 16, "reserve": 5})
        self.assertEqual(s["excluded"], dict(background=26, withheld=0, boundary=56, ambiguous=2))
        self.assertEqual(s["a"], dict(missed_target=0.25, reserve_hit=0.0))
        self.assertEqual(s["b"], dict(missed_target=0.0, reserve_hit=0.2))

    def test_withhold_both_outcomes(self):
        for change, reason in ((dict(references_valid=False), "invalid_references"),
                               (dict(error_mm=1.5), "gap_unresolved"),
                               (dict(error_mm=2), "gap_unresolved")):
            with self.subTest(change=change):
                s = score(dict(EXAMPLE, **change))
                self.assertEqual(s["status"], "abstain")
                self.assertIn(reason, s["reasons"])
                self.assertEqual(s["excluded"]["withheld"], 79)
                for arm in ("a", "b"):
                    self.assertEqual(s[arm], dict(missed_target=None, reserve_hit=None))

    def test_missing_in_either_arm_excludes_both(self):
        s = score(dict(EXAMPLE, error_mm=0, intent=["TTTRR."], a=["#?#..#"], b=[".#???."]))
        self.assertEqual(s["status"], "partial")
        self.assertEqual(s["matched"], dict(target=1, reserve=0))
        self.assertEqual(s["excluded"]["ambiguous"], 4)
        self.assertEqual(s["a"], dict(missed_target=0.0, reserve_hit=None))
        self.assertEqual(s["b"], dict(missed_target=1.0, reserve_hit=None))

    def test_diagonal_and_outside_grid_are_boundaries(self):
        s = score(dict(EXAMPLE, intent=[".TT", "TTT", "TTT"], a=["###"]*3, b=["..."]*3))
        self.assertEqual(s["excluded"]["boundary"], 8)
        self.assertEqual(s["status"], "abstain")
        self.assertIsNone(s["a"]["missed_target"])

    def test_ring_rounding(self):
        for bound, rings in ((0, 0), (0.01, 1), (0.14, 2), (0.141, 3)):
            self.assertEqual(score(dict(EXAMPLE, error_mm=bound, cell_mm=0.07))["rings"], rings)

    def test_invalid_input(self):
        for key in EXAMPLE:
            missing = EXAMPLE.copy()
            del missing[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                score(missing)
        for key, value in (("intent", []), ("a", ["#"]), ("b", ["!"] * 7),
                           ("b", ["!" * 15] * 7), ("cell_mm", 0), ("gap_mm", -1),
                           ("error_mm", -1), ("error_mm", float("nan")), ("cell_mm", True),
                           ("synthetic", 0), ("references_valid", "true"), ("study_id", "")):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                score(dict(EXAMPLE, **{key: value}))


if __name__ == "__main__":
    unittest.main()
