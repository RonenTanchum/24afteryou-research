"""Recalculate three comparisons from the published 24AfterYou tables."""

import csv
from collections import Counter
from itertools import product
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def read_table(name):
    with (DATA / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def flower():
    rows = read_table("flower.csv")
    order = [int(r["ordinal"]) for r in rows]
    check(len(rows) == 54 and order == sorted(set(order)), "Check flower ordinals")
    petals = {}
    for row in rows:
        if row["part"] == "petal":
            petals.setdefault(row["colour"], int(row["ordinal"]))
    first, last = petals["sky blue"], petals["yellow"]
    print(f"Flower   {last:,} − {first:,} − 1 = {last - first - 1:,} intervening paths")


def reach():
    grids = {}
    groups = ("unreached", "single", "same_only", "different_only", "both")
    for raw in read_table("reach.csv"):
        width, x, y = (float(raw[k]) for k in ("width_mm", "shift_x_mm", "shift_y_mm"))
        r = {k: int(v) for k, v in raw.items() if not k.endswith("_mm")}
        n = r["cells"]
        check(n == 1352 * 1932 and sum(r[k] for k in groups) == n, "Check partitions")
        check(min(r.values()) >= 0, "Negative cell count")
        revisited = n - r["unreached"] - r["single"]
        long_span = r["span_over_1000"]
        multi = r["multicolour_span_over_1000"]
        check(multi <= long_span <= revisited, "Check nested counts")
        check(multi <= r["different_only"] + r["both"], "Check colour counts")
        values = grids.setdefault(width, {})
        check((x, y) not in values, "Duplicate grid")
        values[x, y] = 100 * r["unreached"] / n
        if (width, x, y) == (6, 0, 0):
            print(f"6 mm     {revisited:,} revisited points")
            print(f"         {long_span:,} span over 1,000 positions ({long_span/revisited:.2%})")
            print(f"         {multi:,} of those see multiple colours ({multi/long_span:.2%})")

    check(set(grids) == {4, 5, 6, 7, 7.5, 8}, "Check the six widths")
    offsets = set(product((-0.125, 0, 0.125), repeat=2))
    print("Width    Unreached on centre grid    Range across nine grids")
    for width, grid in sorted(grids.items()):
        check(set(grid) == offsets, "Check grid shifts")
        lo, hi = min(grid.values()), max(grid.values())
        print(f"{width:>3g} mm   {grid[0, 0]:>6.2f}%                     {lo:.4f}% – {hi:.4f}%")


def direction():
    rows = read_table("direction.csv")
    constrained = {"P05", "P20"}
    colours = {r["colour_id"] for r in rows}
    check(len(rows) == len(colours) == 9 and constrained <= colours, "Check colours")
    total, other = Counter(), Counter()
    for row in rows:
        n = Counter({k: int(v) for k, v in row.items() if k != "colour_id"})
        check(min(n.values()) >= 0, "Negative stroke count")
        check(n["paths"] == n["unchanged"] + n["less_only"] + n["more_only"] + n["both"],
              "Check direction totals")
        total.update(n)
        if row["colour_id"] in constrained:
            check(n["more_only"] + n["both"] == 0, "Unexpected increase")
        else:
            other.update(n)

    for group, counts, kind in (("All colours", total, "less_only"),
                                ("Other seven", other, "both")):
        changed = counts["paths"] - counts["unchanged"]
        count = counts[kind]
        action = "only ease off" if kind == "less_only" else "vary in both directions"
        print(f"{group}   {count:,} of {changed:,} changed paths ({count/changed:.2%}) {action}")


if __name__ == "__main__":
    flower()
    reach()
    direction()
