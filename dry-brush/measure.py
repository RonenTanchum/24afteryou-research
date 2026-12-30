"""Read the N4 evidence strip and independently reconstruct expected coverage.

    python3 measure.py                 # verify published frames and CSV
    python3 measure.py RUN/evidence.png --csv > new.csv
"""
import argparse
import csv
import hashlib
import io
from pathlib import Path

import numpy as np
from PIL import Image

from scene import CASES, ROOT, SEED, probe


def field(frame, seed=SEED):
    """Piecewise cubic interpolation of a periodic lattice. Source coordinates."""
    def hash_value(x, y):
        n = (seed + x*747796405 + (y % 6)*2891336453) % 2**32
        n = ((n ^ (n >> 16))*2246822519) % 2**32
        n = ((n ^ (n >> 13))*3266489917) % 2**32
        return ((n ^ (n >> 16)) >> 20) / 2048 - 1

    def interp(a, b, fraction):
        return a + (b-a)*fraction**2*(3-2*fraction)

    t, v = divmod(frame, 8)
    values = []
    for col in range(80):
        i, u = divmod(col, 8)
        pair = [interp(hash_value(i, j), hash_value(i+1, j), u/8) for j in (t, t+1)]
        values.append(interp(*pair, v/8))
    return np.floor(32*np.array(values)+0.5)/16


def read_strip(path, count=57):
    with Image.open(path) as im:
        if im.mode != "RGBA" or im.size != (384, count*48):
            raise ValueError(f"Expected {count} stacked 384 × 48 RGBA frames")
        return np.asarray(im).reshape(count, 48, 384, 4)


def tiles(frame):
    return frame.reshape(48, 4, 96, 4).transpose(1, 0, 2, 3)[:, 8:40, 8:88]


def predict(case, d):
    """Reference in continuous alpha units. The two gaps never reach an edge."""
    if case == "bare":
        return 2400 - np.abs(d).sum(), 160 - np.minimum(1, np.abs(d)).sum()
    if case == "matte":
        total = (0.75 - d/8).sum()
        return 30*total, 2*total
    return 2400.0, 160.0


def ideal_plane(case, d, upper=10):
    """Evaluate each row at its predicted source ordinate with linear sampling."""
    y = np.arange(32)[:, None]
    s = y + (d if case in ("bare", "padded") else np.zeros(80))
    plane = 1 - sum(np.maximum(1 - np.abs(s-j), 0) for j in (upper, 21))
    if case == "bare":
        plane *= np.clip(s+1, 0, 1) * np.clip(32-s, 0, 1)
    if case == "matte":
        plane *= 0.75 - d/8
    return plane


def centres(alpha):
    """Centroid of missing alpha inside a 7-row window around each gap."""
    found = []
    for origin in (10, 21):
        rows = np.arange(origin-3, origin+4)
        ink = alpha[rows]
        baseline = ink.max(axis=0)
        if np.any(baseline <= 0):
            raise ValueError("No local ink to locate gap")
        deficit = 1 - ink/baseline
        if not np.allclose(deficit.sum(axis=0), 1, atol=0.02):
            raise ValueError("Gap no longer resolves as a one-row deficit")
        found.append((deficit*rows[:, None]).sum(axis=0)/deficit.sum(axis=0))
    return np.array(found)


def require(condition, context):
    if not condition:
        raise ValueError(context)


def verify(frames):
    for ia, ib, label in [(0,48,"seam"), (12,49,"cold"), (36,50,"first 36"),
                          (12,51,"backward"), (36,52,"repeat")]:
        require(np.array_equal(frames[ia], frames[ib]), "RGBA mismatch: "+label)
    require(np.array_equal(np.roll(frames[55], 3, axis=1), frames[12]), "Camera registration")
    require(not np.array_equal(frames[56], frames[12]), "Second seed had no effect")
    require(all(np.array_equal(im, tiles(frames[54])[0]) for im in tiles(frames[54])),
            "Gain zero changed the artwork")
    for i, fr in enumerate(frames):
        normal = np.roll(fr, 3, axis=1) if i == 55 else fr
        require(normal[..., 3].sum() == tiles(normal)[..., 3].sum(), f"Mask leak at index {i}")
        still, bare, padded, _ = tiles(normal)
        require(np.array_equal(still, tiles(frames[0])[0]), "Static reference changed")
        require(np.array_equal(bare[2:-2], padded[2:-2]), f"Interior differs at {i}")
        require(np.all(padded[[0, 1, 30, 31], :, 3] == 255), f"Padded edge missing at {i}")


def measurements(frames):
    verify(frames)
    for idx in [*range(48), 53, 56]:
        step = idx == 53
        group = "step" if step else "seed215" if idx == 56 else "seed214"
        f = idx if idx < 48 else 12
        d = np.repeat([-2, 2], 40) if step else field(f, SEED + (idx == 56))
        for case, tile in zip(CASES, tiles(frames[idx])):
            alpha = tile[:, :, 3].astype(float)/255
            delta8 = np.abs(tile[..., 3] - 255*ideal_plane(case, d)).max()
            require(delta8 <= 1.0, f"Off by more than one alpha count in {case}, {group}, {f}")
            gap = centres(alpha) - np.array([[10], [21]])
            want = -d if case in ("bare", "padded") else np.zeros_like(d)
            error = np.max(np.abs(gap-want))
            predicted, rim = predict(case, d)
            measured = alpha.sum()
            edges = alpha[[0,-1]].sum()
            require(error < .015, f"Gap position differs in {case}, {group}, {f}")
            # 8-bit alpha, interpolation and shader precision. Thresholds are
            # regression checks on this renderer, not cross-backend tolerances.
            require(abs(measured-predicted) < (5 if case == "matte" else 1),
                    f"Coverage differs in {case}, {group}, {f}")
            require(abs(edges-rim) < 1, f"Edge coverage differs in {case}, {group}, {f}")
            yield dict(test=group, frame=f, case=case,
                       alpha_sum=f"{measured:.6f}", ideal_alpha=f"{predicted:.6f}",
                       edge_sum=f"{edges:.6f}", ideal_edge=f"{rim:.6f}",
                       mean_abs_gap_shift=f"{np.abs(gap).mean():.6f}",
                       max_gap_error=f"{error:.6f}", max_alpha_error_u8=f"{delta8:.7f}",
                       rgba_sha256=hashlib.sha256(tile.tobytes()).hexdigest())


def margin_rows(frames):
    """Bring a reserve to the mask, then beyond it. Analyse the padded tile."""
    require(np.array_equal(frames[0], frames[48]), "Margin loop seam")
    for f, frame in enumerate(frames):
        panel = tiles(frame)
        require(panel[..., 3].sum() == frame[..., 3].sum(), "Margin mask leak")
        still, bare, padded, _ = panel
        require(np.array_equal(still, tiles(frames[0])[0]), "Margin reference changed")
        require(np.array_equal(bare[2:-2], padded[2:-2]), "Margin interior differs")
        r = min(2, max(0, min(f-4, 44-f)/8))
        d = np.repeat([-r, r], 40)
        ideal = ideal_plane("padded", d, upper=1)
        delta = np.abs(padded[..., 3] - 255*ideal).max()
        require(delta <= 1, f"Unexpected margin alpha at frame {f}")
        a = padded[..., 3].astype(float)/255
        # The first eight rows include all of the upper gap that is still visible.
        reserve = (1-a[:8]).sum()
        yield dict(frame=f, shift=r, alpha_sum=f"{a.sum():.6f}",
                   edge_sum=f"{a[[0, -1]].sum():.6f}", reserve=f"{reserve:.6f}",
                   ideal_reserve=80-40*max(0, r-1), max_alpha_error_u8=delta)


def as_csv(rows):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", nargs="?", type=Path, default=ROOT/"evidence.png")
    ap.add_argument("--csv", action="store_true")
    ap.add_argument("--margin", action="store_true", help="check margin.png next to the strip")
    args = ap.parse_args()
    if args.margin:
        table = as_csv(list(margin_rows(read_strip(args.path.with_name("margin.png"), 49))))
        if args.csv:
            print(table, end="")
        else:
            require(table == (ROOT/"margin.csv").read_text(), "Margin CSV differs")
            print("Verified 49 near-edge frames and the padded tile measurements.")
        return
    require((ROOT/"probe.nothing").read_text() == probe(), "Unexpected probe scene")
    rows = list(measurements(read_strip(args.path)))
    csv_data = as_csv(rows)
    if args.csv:
        print(csv_data, end="")
        return
    require(csv_data == (ROOT/"metrics.csv").read_text(), "CSV differs. Inspect with --csv")
    print("Verified 57 RGBA frames, comparison controls and 200 rows.")
    for case in CASES:
        part = [r for r in rows if r["case"] == case and r["test"] == "seed214"]
        print(case)
        for key in ("alpha_sum", "edge_sum", "mean_abs_gap_shift", "max_gap_error", "max_alpha_error_u8"):
            values = np.array([float(r[key]) for r in part])
            print(f"  {key}: mean {values.mean():.6f}  min {values.min():.6f}  max {values.max():.6f}")


if __name__ == "__main__":
    main()
