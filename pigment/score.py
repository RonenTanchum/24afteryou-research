"""Two arcs, one protected opening. Requires NumPy and Pillow.

    python3 -B pigment/score.py target target.png
    python3 -B pigment/score.py score canvas.png --blank-rgb 251 250 243

Score the full aspect-corrected canvas, never a camera view or cropped preview.
The 100-unit square is centred on the page and spans its shorter dimension.
The two simulator conditions share a measured RGB blank of (251, 250, 243).
Use that blank for every simulator round. The default white is for synthetic
controls. Count marks at 0.15 darkness, and report 0.10 and 0.20 for sensitivity.
No alignment to the paint, adaptive threshold or best-of-round selection.
"""

import argparse
import json

import numpy as np
from PIL import Image


THRESHOLD = 0.15
SENSITIVITY = (0.10, 0.20)
INK = (18, 26, 24)


def _grid(width, height):
    if min(width, height) <= 0:
        raise ValueError("Canvas dimensions must be positive")
    step = 100.0 / min(width, height)
    x = (np.arange(width, dtype=float) + 0.5 - width / 2) * step
    y = (np.arange(height, dtype=float) + 0.5 - height / 2) * step
    return x, y, step


def _inside(x, y):
    """Exact stroke membership at paired x,y offsets from the paper centre.

    Reflect the two quadratic arcs onto the positive x half-plane. Their shared
    centreline is (7 + 60u², 64u), where -0.5 <= u <= 0.5. The nearest point
    solves u³ + 3a²u = b. Within the stroke bounding box the root is unique.
    Clamping u to the interval also gives the circular ends of the strokes.
    """
    d = np.abs(x) - 7
    # Beyond d=19 horizontal distance excludes the pixel. Cap d in the
    # square root so even the outer antialias samples have a real solution.
    a = np.sqrt((4096 - 120 * np.minimum(d, 19)) / 21600)
    b = 64 * y / 7200
    u = 2 * a * np.sinh(np.arcsinh(b / (2 * a**3)) / 3)
    u = np.clip(u, -0.5, 0.5)
    return (d - 60 * u**2)**2 + (y - 64 * u)**2 <= 16


def masks(width, height):
    """Boolean arc and reserve masks at pixel centres, indexed as [row, col]."""
    x, y, _ = _grid(width, height)
    brush = (np.abs(y[:, None]) <= 36) & (np.abs(x) <= 26) & (np.abs(x) >= 3)
    rows, cols = np.nonzero(brush)
    brush[rows, cols] = _inside(x[cols], y[rows])
    reserve = (np.abs(y[:, None]) <= 10) & (np.abs(x) <= 2)
    return brush, reserve


def target(width=1000, height=1000):
    """RGB reference with 8×8 subpixel coverage along the edge, no annotations."""
    x, y, step = _grid(width, height)
    brush, _ = masks(width, height)
    # Only pixels next to a change in membership need antialiasing.
    edge = np.zeros_like(brush)
    for axis in (0, 1):
        for shift in (-1, 1):
            edge |= brush != np.roll(brush, shift, axis=axis)
    rows, cols = np.nonzero(edge)
    hits = np.zeros(rows.size, dtype=np.uint8)
    offsets = ((np.arange(8) + 0.5) / 8 - 0.5) * step
    for dy in offsets:
        for dx in offsets:
            hits += _inside(x[cols] + dx, y[rows] + dy)
    rgb = np.full((height, width, 3), 255, dtype=np.uint8)
    rgb[brush] = INK
    rgb[rows, cols] = np.rint(255 - hits[:, None] / 64 * (255 - np.array(INK)))
    return Image.fromarray(rgb)


def _measure(marked, brush, reserve):
    target_pixels = int(brush.sum())
    protected_pixels = int(reserve.sum())
    if not target_pixels or not protected_pixels:
        raise ValueError("Canvas resolution cannot resolve both scoring masks")
    missed = int((brush & ~marked).sum())
    covered = int((reserve & marked).sum())
    return {
        "marked_pixels": int(marked.sum()),
        "marked_outside_both": int((marked & ~brush & ~reserve).sum()),
        "missing_paint": missed / target_pixels,
        "lost_white": covered / protected_pixels,
        "missed_pixels": missed,
        "target_pixels": target_pixels,
        "covered_reserve_pixels": covered,
        "reserve_pixels": protected_pixels,
    }


def score(image, blank_rgb=(255, 255, 255)):
    """Return fractions in [0, 1] for a PIL image or path to a saved canvas.

    Composite transparency over blank_rgb. Signed darkness is
    (sum(blank_rgb) - sum(pixel_rgb)) / sum(blank_rgb) on 8-bit RGB values.
    Pixels brighter than blank have negative darkness. A mark is any pixel
    at or above the threshold. These scores alone cannot establish pigment load.
    """
    if not isinstance(image, Image.Image):
        with Image.open(image) as canvas:
            return score(canvas, blank_rgb)
    if len(blank_rgb) != 3 or any(
        not isinstance(c, (int, np.integer)) or not 0 <= c <= 255 for c in blank_rgb
    ):
        raise ValueError("blank_rgb must contain three integers from 0 to 255")
    blank_rgb = tuple(map(int, blank_rgb))
    baseline = sum(blank_rgb)
    if not baseline:
        raise ValueError("blank_rgb must have a positive sum")
    rgba = image.convert("RGBA")
    blank = Image.new("RGBA", image.size, (*blank_rgb, 255))
    rgb = np.asarray(Image.alpha_composite(blank, rgba).convert("RGB"))
    darkness = (baseline - rgb.sum(axis=2, dtype=np.int16)) / baseline
    brush, reserve = masks(*image.size)
    return {
        "width": image.width,
        "height": image.height,
        "blank_rgb": list(blank_rgb),
        "threshold": THRESHOLD,
        **_measure(darkness >= THRESHOLD, brush, reserve),
        "sensitivity": {
            f"{t:.2f}": _measure(darkness >= t, brush, reserve)
            for t in SENSITIVITY
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    reference = commands.add_parser("target", help="Write the plain 1000 px PNG reference")
    reference.add_argument("output")
    analyse = commands.add_parser("score", help="Read an aspect-corrected painting")
    analyse.add_argument("canvas")
    analyse.add_argument("--blank-rgb", type=int, nargs=3, metavar=("R", "G", "B"),
                         default=(255, 255, 255),
                         help="Use 251 250 243 for simulator canvases. Default is 255 255 255.")
    args = parser.parse_args()
    if args.command == "target":
        target().save(args.output, format="PNG")
    else:
        print(json.dumps(score(args.canvas, args.blank_rgb), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
