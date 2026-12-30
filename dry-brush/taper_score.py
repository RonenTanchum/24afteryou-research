"""Score stored N4 frames against the requested field and a measured inner gap."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from measure import as_csv, field, read_strip, require, tiles
from taper_run import H, MODES, ROOT, SEEDS, W


def load_tiles(path):
    with Image.open(path) as im:
        require(im.size == (W*7, H*7) and im.mode == "RGBA", "Unexpected atlas")
        grid = np.asarray(im).reshape(7, H, 7, W, 4)
    all_frames = grid.transpose(0, 2, 1, 3, 4).reshape(49, len(SEEDS), 48, len(MODES), 96, 4)
    crop = all_frames.transpose(0, 1, 3, 2, 4, 5)[:, :, :, 8:40, 8:88]
    require(all_frames[..., 3].sum() == crop[..., 3].sum(), "Mask leak")
    require(np.array_equal(all_frames[0], all_frames[-1]), "Loop seam")
    old = np.stack([tiles(f)[2] for f in read_strip(ROOT/"margin.png", 49)])
    require(np.abs(crop[:, 0, 0, ..., 3].astype(int)-old[..., 3]).max() <= 1,
            "Ramp differs from the original by more than one alpha count")
    return crop[:-1]


def requested(seed):
    if seed:
        return np.stack([field(f, seed) for f in range(48)])
    r = np.clip(np.minimum(np.arange(48)-4, 44-np.arange(48))/8, 0, 2)
    return r[:, None]*np.repeat([-1, 1], 40)


def policy(mode, d):
    if mode == "global":
        return d/2
    if mode == "outward":
        return np.minimum(d, d/2)
    if mode == "soft":
        u = np.clip((d-.5)/1.5, 0, 1)
        return np.where(d > .5, .5 + .5*(3*u - 3*u*u + u**3), d)
    if mode in ("cap", "guard"):
        return np.minimum(d, 1 if mode == "cap" else 0)
    if mode == "glide":
        q = d - .625
        return np.where(d <= .625, d, np.where(d < .875, d-1.6*q*q, .6+.2*d))
    if mode in ("free", "inset"):
        return d
    raise ValueError(mode)


def check_pixels(batch, seed):
    """Compare all 32 rows, including both edges and the intervening blue."""
    d = requested(seed)
    rows = np.arange(32)[None, :, None]
    errors = []
    for j, mode in enumerate(MODES):
        pos = (3 if mode == "inset" else 1) - policy(mode, d)
        lower = 21 - (d/2 if mode == "global" else d)
        expected = np.minimum(1, np.minimum(abs(rows-pos[:, None]), abs(rows-lower[:, None])))
        diff = np.abs(batch[:, j, :, :, 3] - 255*expected).max()
        require(diff < 1.5, f"Alpha model mismatch at {seed}, {mode}: {diff}")
        errors.append(diff)
    return errors


def track(alpha, start, home):
    """Missing alpha and its centroid relative to the authored row."""
    deficit = 255 - alpha[:, start:start+8].astype(float)
    white = deficit.sum(axis=1)
    offsets = np.arange(start, start+8)-home
    pos = (deficit*offsets[None, :, None]).sum(axis=1)
    motion = np.divide(pos, white, out=np.full_like(pos, np.nan), where=white > 0)
    return white, motion


def velocity(y):
    return np.roll(y, -1, axis=0)-y


def reversals(v, threshold):
    """Direction changes around each loop after removing near-stationary steps."""
    count = 0
    for col in v.T:
        signs = np.sign(col[abs(col) >= threshold])
        count += int((signs != np.roll(signs, 1)).sum())
    return count


def summarise(batch, seed, threshold=.01, errors=None):
    # Pool over seeds by concatenating columns, never by connecting different loops.
    lower_ref = track(batch[:, 0, ..., 3], 17, 21)[1]
    ref = velocity(lower_ref)
    active = abs(ref) >= threshold
    for j, mode in enumerate(MODES):
        alpha = batch[:, j, ..., 3]
        white, y = track(alpha, 0, 3 if mode == "inset" else 1)
        lower = track(alpha, 17, 21)[1]
        ok = np.all((white >= 254) & (white <= 256))
        if mode != "free":
            require(ok, f"White changed in {mode} at {seed}")
        v = velocity(y)

        def pct(a, b):
            return f"{100*a/b:.5f}"

        yield dict(test=seed, mode=mode, samples=white.size,
                   white_pct=pct(white.sum(), 255*white.size),
                   min_white_pct=pct(white.min(), 255), lost=int((white < 254).sum()),
                   vanished=int((white == 0).sum()), top_touched=int((alpha[:, 0] < 255).sum()),
                   reference_active=int(active.sum()),
                   travel_pct=pct(abs(v).sum(), abs(ref).sum()) if ok else "",
                   offset_pct=pct(abs(y).sum(), abs(lower_ref).sum()) if ok else "",
                   pause_pct=pct((abs(v[active]) < threshold).sum(), active.sum()) if ok else "",
                   exact_stops=int((v[active] == 0).sum()) if ok else "",
                   below_005=int((abs(v[active]) < .005).sum()) if ok else "",
                   below_010=int((abs(v[active]) < .010).sum()) if ok else "",
                   below_020=int((abs(v[active]) < .020).sum()) if ok else "",
                   reversals=reversals(v, threshold) if ok else "",
                   reference_reversals=reversals(ref, threshold),
                   inner_travel_pct=pct(abs(velocity(lower)).sum(), abs(ref).sum()),
                   max_error_u8=f"{errors[j]:.6f}" if errors is not None else "")


def pool(data):
    return np.concatenate([data[:, i] for i in range(1, len(SEEDS))], axis=3)


def results(data):
    errors = []
    for i, seed in enumerate(SEEDS):
        batch = data[:, i]
        errors.append(check_pixels(batch, seed))
        yield from summarise(batch, seed or "ramp", errors=errors[-1])
    yield from summarise(pool(data), "pooled", errors=np.max(errors[1:], axis=0))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("atlas", type=Path, nargs="?", default=ROOT/"taper.png")
    ap.add_argument("--csv", action="store_true")
    args = ap.parse_args()
    entries = list(results(load_tiles(args.atlas)))
    if args.csv:
        print(as_csv(entries), end="")
    else:
        require(as_csv(entries) == (ROOT/"taper.csv").read_text(), "CSV differs")
        print(as_csv(entries[-len(MODES):]), end="")
