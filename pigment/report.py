"""Check input integrity and reproduce every row of the two-arcs pilot CSV.

    python3 -B pigment/report.py
    python3 -B pigment/report.py --csv > my-results.csv
"""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

if __package__:
    from .score import THRESHOLD, masks, score, target
else:
    from score import THRESHOLD, masks, score, target

HERE = Path(__file__).resolve().parent
MODES = ("infinite", "finite")
BLANK = (251, 250, 243)
SIZE = (1024, 725)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verified(folder, name, sha256):
    path = folder / name
    require(hashlib.sha256(path.read_bytes()).hexdigest() == sha256,
            f"SHA-256 mismatch for {name}")
    return path


def controls(folder, manifest):
    for name in ("target.png", "goal.txt", "blank.png"):
        verified(folder, name, manifest["inputs"][name])
    with Image.open(folder / "target.png") as img:
        require(np.array_equal(np.asarray(img.convert("RGB")), np.asarray(target())),
                "Reference differs from the generated target")
    with Image.open(folder / "blank.png") as img:
        require(img.size == SIZE and np.all(np.asarray(img.convert("RGBA")) == (*BLANK, 255)),
                "Blank is not the recorded uniform paper")
    # Analytic positive control at the exact output dimensions.
    ideal = score(target(*SIZE), BLANK)
    require((ideal["missing_paint"], ideal["lost_white"]) == (0, 0),
            "Failed registered positive control")


def midline_gap(marked):
    """Unmarked pixels between innermost left/right marks at paper mid-height.

    Exploratory, added after the first infinite sheet. The recorded canvas
    has one central row and its centre lies between the two central columns.
    With no mark on either side the opening is unbounded and left undefined.
    """
    height, width = marked.shape
    require(height % 2 == 1 and width % 2 == 0, "Need odd height, even width")
    line = marked[height // 2]
    left = np.flatnonzero(line[:width // 2])
    right = np.flatnonzero(line[width // 2:])
    if not left.size or not right.size:
        return None
    return int(width // 2 + right[0] - left[-1] - 1)


def rows(folder=HERE):
    manifest = json.loads((folder / "sessions.json").read_text(encoding="utf-8"))
    controls(folder, manifest)
    brush, reserve = masks(*SIZE)
    seen = set()
    events = list(csv.DictReader((folder / "events.csv").read_text().splitlines()))
    reference = manifest["sessions"]["infinite"]["rounds"][-1]["ordered_commands_sha256"]
    observed = 0
    for key, mode in [(k, m) for k in ("sessions", "fixed_controls") for m in MODES]:
        session = manifest[key][mode]
        fixed = key == "fixed_controls"
        kind = "fixed" if fixed else "agent"
        require(session["pigment_mode"] == mode and session["group_seed"] == 107,
                f"Wrong session settings for {mode}")
        require([r["round"] for r in session["rounds"]] == ([1] if fixed else [1, 2, 3]),
                f"Expected one canvas for each connected round of {mode}")
        for record in session["rounds"]:
            n = record["round"]
            name = f"fixed-{mode}.png" if fixed else f"{mode}-{n}.png"
            if fixed:
                require(record["ordered_commands_sha256"] == reference,
                        "Control command digest differs from infinite round 3")
            subset = [e for e in events if (e["condition"], e["pigment_mode"], e["round"])
                      == (kind, mode, str(n))]
            observed += len(subset)
            require([int(e["action"]) for e in subset] == list(range(1, record["action_count"] + 1))
                    and Counter(e["status"] for e in subset) == record["feedback"]
                    and sum(int(e["waypoints_requested"]) for e in subset) == record["waypoints_requested"]
                    and abs(float(subset[-1]["simulated_time_s"]) - record["simulated_time_s"]) < 0.00015,
                    f"Inconsistent action log for {name}")
            guid = record["episode_guid"]
            require(guid and guid not in seen, f"Missing or reused episode for {name}")
            seen.add(guid)
            require(1 <= record["action_count"] <= 96 and
                    (record["explicit_submission"] or record["action_count"] == 96),
                    f"Unexpected termination for {name}")
            path = verified(folder, name, record["physical_sha256"])
            with Image.open(path) as canvas:
                require(canvas.size == SIZE and canvas.convert("RGBA").getextrema()[3] == (255, 255),
                        f"Expected an opaque aspect-corrected canvas for {name}")
                primary = score(canvas, BLANK)
                white = score(canvas)
                # Additional spatial diagnostic, excluded from the two primary scores.
                rgb = np.asarray(canvas.convert("RGB"))
                mark = (sum(BLANK) - rgb.sum(axis=2, dtype=np.int16)) / sum(BLANK) >= THRESHOLD
                outside = int((mark & ~brush & ~reserve).sum())
                marked = int(mark.sum())
                inside = mark & brush
                left = int(inside[:, :SIZE[0] // 2].sum())
                right = int(inside[:, SIZE[0] // 2:].sum())
            require(left + right == primary["target_pixels"] - primary["missed_pixels"]
                    and primary["marked_pixels"] == marked and primary["marked_outside_both"] == outside,
                    f"Mask totals failed for {name}")
            require(marked == outside + primary["target_pixels"] - primary["missed_pixels"]
                    + primary["covered_reserve_pixels"], f"Pixel accounting failed for {name}")
            yield {
                "condition": kind, "pigment_mode": mode, "round": n, "actions": record["action_count"],
                "simulated_seconds": f'{record["simulated_time_s"]:.4f}',
                "missed_pixels": primary["missed_pixels"], "target_pixels": primary["target_pixels"],
                "covered_reserve_pixels": primary["covered_reserve_pixels"],
                "reserve_pixels": primary["reserve_pixels"],
                "marked_pixels": marked, "marked_outside_both": outside,
                "left_arc_hits": left, "right_arc_hits": right,
                "midline_gap_px": midline_gap(mark),
                **{f"{metric}_{tag}": f"{result[metric]:.8f}"
                   for tag, result in [("15", primary), ("10", primary["sensitivity"]["0.10"]),
                                       ("20", primary["sensitivity"]["0.20"]), ("15_white", white)]
                   for metric in ("missing_paint", "lost_white")},
            }

    require(observed == len(events), "Unexpected event rows")


def csv_text(records):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="Emit regenerated CSV to stdout")
    args = parser.parse_args()
    records = list(rows())
    regenerated = csv_text(records)
    if args.csv:
        print(regenerated, end="")
        return
    require(regenerated == (HERE / "results.csv").read_text(encoding="utf-8"),
            "The published table differs from the recomputed measurements")
    print("Inputs, six agent canvases and two controls verified. CSV reproduced.\n")
    print("condition   mode       round   missing paint   lost white     marks outside both masks")
    for r in records:
        print(f'{r["condition"]:12}{r["pigment_mode"]:10} {r["round"]:>5} {float(r["missing_paint_15"]):>15.2%}'
              f' {float(r["lost_white_15"]):>12.2%} {r["marked_outside_both"]:>28,}')


if __name__ == "__main__":
    main()
