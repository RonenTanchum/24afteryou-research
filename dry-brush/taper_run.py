"""Generate the preview and render the full comparison on a local N4 CLI."""
import argparse
from pathlib import Path
from shutil import copyfile

import numpy as np
from PIL import Image

from scene import ROOT, filter_xml, rect
from render import render

SEEDS = [0, *range(214, 230)]  # 0 selects the earlier two-half ramp
MODES = ("free", "global", "outward", "soft", "cap", "guard", "inset", "glide")
W, H = 96*len(MODES), 48*len(SEEDS)


def project(seeds):
    items = [f'<scene width="{W}" height="{48*len(seeds)}" frame-rate="24">']
    for i, seed in enumerate(seeds):
        for j, mode in enumerate(MODES):
            upper = 3 if mode == "inset" else 1
            items.append(f'  <!-- {mode}, seed {seed} -->')
            items.append(f'  <group translate-x="{8+96*j}" translate-y="{8+48*i}">')
            for lo, hi in ((-2, upper), (upper+1, 21), (22, 34)):
                items.append("    " + rect(-2, lo, 84, hi-lo, "#234458FF"))
            items.append("    " + rect(10, 14, 60, 4, "#FFD879FF"))
            items.append("    " + filter_xml("taper", dict(seed=seed, policy=j)))
            items.append('    <mask type="geometry">' + rect(0, 0, 80, 32) + '</mask>')
            items.append("  </group>")
    return "\n".join(items + ["</scene>", ""])


def run(cli, out):
    out.mkdir(parents=True, exist_ok=False)
    copyfile(ROOT/"taper.wgsl", out/"taper.wgsl")
    if (ROOT/"taper.nothing").read_text() != project(SEEDS[:2]):
        raise ValueError("Preview scene differs from the generator")
    full = out/"all.nothing"
    full.write_text(project(SEEDS))
    atlas = Image.new("RGBA", (W*7, H*7))
    for f, pixels in enumerate(render(cli, full, range(49), out/"forward")):
        atlas.paste(Image.fromarray(pixels), (W*(f % 7), H*(f//7)))
    for folder, order in [("cold", [12]), ("reverse", [36, 12, 36])]:
        for n, pixels in zip(order, render(cli, full, order, out/folder), strict=True):
            x, y = W*(n % 7), H*(n//7)
            np.testing.assert_array_equal(pixels, np.asarray(atlas.crop((x, y, x+W, y+H))))
    atlas.save(out/"taper.png")
    print("49 forward frames plus cold and reverse checks passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cli", type=Path, nargs="?")
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    if args.cli is None:
        (ROOT/"taper.nothing").write_text(project(SEEDS[:2]))
    elif args.output is None:
        parser.error("supply a fresh output directory")
    else:
        run(args.cli.resolve(strict=True), args.output.resolve())
