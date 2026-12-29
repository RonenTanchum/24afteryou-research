"""Offline brush reload study. Coordinates are complex numbers in millimetres."""

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from math import isfinite
from typing import Iterable, Iterator

EPS = 1e-9  # mm, a rounding tolerance only


@dataclass(frozen=True)
class Pass:
    load: int       # one-based, first load is already available
    stroke: int     # zero-based input path index
    start_mm: float  # arc distances local to this source stroke
    end_mm: float
    points: tuple[complex, ...]


def _measure(path):
    points, distances = [], []
    for raw in path:
        z = complex(raw)
        if not (isfinite(z.real) and isfinite(z.imag)):
            raise ValueError("expected finite coordinates")
        if points and z == points[-1]:
            continue
        s = distances[-1] + abs(z - points[-1]) if points else 0.0
        if not isfinite(s) or (distances and s <= distances[-1]):
            raise ValueError("path is outside working precision")
        points.append(z)
        distances.append(s)
    return points, distances


def _slice(points, distances, a, b):
    """Interpolate two boundaries, retaining every vertex strictly between."""
    def at(s):
        i = bisect_left(distances, s)
        if distances[i] == s:
            return points[i]
        t = (s - distances[i - 1]) / (distances[i] - distances[i - 1])
        return points[i - 1] + t * (points[i] - points[i - 1])

    inside = points[bisect_right(distances, a):bisect_left(distances, b)]
    return (at(a), *inside, at(b))


def split_by_load(paths: Iterable[Iterable[complex]], budget_mm: float,
                  overlap_mm: float = 0.0) -> Iterator[Pass]:
    """Share a contact budget across ordered paths of one colour. Never join them."""
    if not (isfinite(budget_mm) and isfinite(overlap_mm)
            and 0 <= overlap_mm < budget_mm and budget_mm - overlap_mm > EPS):
        raise ValueError("need a finite budget and nonnegative overlap with room to advance")

    load, remaining = 1, budget_mm
    for stroke, path in enumerate(paths):
        points, distances = _measure(path)
        if len(points) < 2:
            continue
        total = distances[-1]
        # If we'd replay the entire first fragment, start this stroke fresh.
        if remaining <= EPS or (total > remaining + EPS and remaining <= overlap_mm + EPS):
            load += 1
            remaining = budget_mm

        start = 0.0
        while True:
            finish = total - start <= remaining + EPS
            end = total if finish else start + remaining
            if end <= start or (not finish and end - overlap_mm <= start):
                raise ValueError("split cannot advance at this precision")
            yield Pass(load, stroke, start, end, _slice(points, distances, start, end))
            if finish:
                remaining = max(0.0, remaining - (end - start))
                break
            # Pay for replay out of the next load. Rewind along the SAME path.
            start = end - overlap_mm
            load += 1
            remaining = budget_mm


# Two synthetic cases for comparing independent implementations.
TURN = (0, 45, 45 + 40j, 80 + 40j)


def arch(t):
    """Cubic with controls (0,0), (0,20), (20,20), (20,0) and exact length 40 mm."""
    return 20 * t * t * (3 - 2 * t) + 60j * t * (1 - t)


if __name__ == "__main__":
    print("Corner study / source intervals in mm")
    for part in split_by_load([TURN], 50, 10):
        print(f"load {part.load}   {part.start_mm:g} to {part.end_mm:g}"
              f"   contact {part.end_mm - part.start_mm:g}")
    curve = [arch(i / 2048) for i in range(2049)]
    first, second = split_by_load([curve + [40]], 50)
    print(f"Arch + straight / first cut {first.points[-1].real - 20:.6f} mm into straight")
