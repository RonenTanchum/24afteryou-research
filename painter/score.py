"""Compare two manual readings of paint on initially bare, matched surfaces.

Supply one JSON object like example.json. Rows run top to bottom, left to right
on a common grid of square cells. In intent, T means intended paint, R means
paper to reserve and . lies outside the study. In a and b, # means visible
paint, . means bare and ? means unclear. Use the same pigment criterion in both.

cell_mm is the pitch, gap_mm the narrowest gap and error_mm the local alignment
uncertainty bound covering both registrations to intent. Set references_valid only when both readings can
distinguish the dried swatch from bare support. Fractions use matched cells.
"""

import argparse
import json
import math
from fractions import Fraction
from pathlib import Path


def distance(record, key):
    value = record.get(key)
    if type(value) not in (int, float) or (isinstance(value, float) and not math.isfinite(value)):
        raise ValueError(f"{key} must be a finite number")
    if value < 0 or (key != "error_mm" and value == 0):
        raise ValueError("Use positive cell and gap widths and a nonnegative error bound")
    return Fraction(str(value))  # Avoid an extra ring at decimal boundaries.


def validate(record):
    if not isinstance(record, dict) or not isinstance(record.get("study_id"), str) or not record["study_id"].strip():
        raise ValueError("Provide a JSON object with a nonempty study_id")
    for key in ("synthetic", "references_valid"):
        if not isinstance(record.get(key), bool):
            raise ValueError(f"{key} must be true or false")
    for key, allowed in (("intent", "TR."), ("a", "#.?"), ("b", "#.?")):
        rows = record.get(key)
        if not isinstance(rows, list) or not rows or not all(isinstance(row, str) and row for row in rows):
            raise ValueError(f"{key} must contain nonempty row strings")
        if len(rows) != len(record["intent"]) or any(len(row) != len(record["intent"][0]) for row in rows):
            raise ValueError("Grids must be rectangular and have the same dimensions")
        if any(set(row) - set(allowed) for row in rows):
            raise ValueError(f"Use only {allowed} in {key}")


def interior(mask, y, x, rings):
    """Keep only cells surrounded on all sides by the same intent."""
    if min(y, x, len(mask) - y - 1, len(mask[0]) - x - 1) < rings:
        return False
    strip = mask[y][x] * (2 * rings + 1)
    return all(mask[i][x-rings:x+rings+1] == strip for i in range(y-rings, y+rings+1))


def score(record):
    validate(record)
    pitch = distance(record, "cell_mm")
    gap = distance(record, "gap_mm")
    error = distance(record, "error_mm")
    rings = math.ceil(error / pitch)
    reasons = []
    if not record["references_valid"]:
        reasons.append("invalid_references")
    if 2 * error >= gap:
        reasons.append("gap_unresolved")

    mask = record["intent"]
    excluded = dict(background=0, withheld=0, boundary=0, ambiguous=0)
    matched = dict(target=0, reserve=0)
    counts = {arm: dict(missed_target=0, reserve_hit=0) for arm in ("a", "b")}
    for y, row in enumerate(mask):
        for x, region in enumerate(row):
            if region == ".":
                excluded["background"] += 1
            elif reasons:
                excluded["withheld"] += 1
            elif rings and not interior(mask, y, x, rings):
                excluded["boundary"] += 1
            elif "?" in (record["a"][y][x], record["b"][y][x]):
                excluded["ambiguous"] += 1
            else:
                matched["target" if region == "T" else "reserve"] += 1
                for arm in counts:
                    paint = record[arm][y][x] == "#"
                    counts[arm]["missed_target"] += region == "T" and not paint
                    counts[arm]["reserve_hit"] += region == "R" and paint

    available = sum(n > 0 for n in matched.values())
    if not reasons:
        reasons = [f"no_matched_{key}" for key, n in matched.items() if not n]
    result = dict(study_id=record["study_id"], synthetic=record["synthetic"],
                  status=("abstain", "partial", "ok")[available], reasons=reasons,
                  rings=rings, excluded=excluded, matched=matched)
    for arm, values in counts.items():
        result[arm] = {}
        for metric, region in (("missed_target", "target"), ("reserve_hit", "reserve")):
            n = matched[region]
            result[arm][metric] = values[metric] / n if n else None
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path, help="Path to a JSON pair")
    args = parser.parse_args()
    try:
        print(json.dumps(score(json.loads(args.record.read_text(encoding="utf-8"))), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
