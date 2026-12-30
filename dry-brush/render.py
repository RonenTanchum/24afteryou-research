"""Render trusted local study scenes in fresh native Nothing CLI sessions.

Supply the local CLI executable. --allow-shaders is scoped to our own scenes.
The publication strip stores lossless, uncomposited, decoded RGBA samples.
Never publish project paths, receipts or the renderer.
"""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image

from scene import ROOT, prepare

# The order is part of the data format. The first call includes the loop seam.
JOBS = [
    ("sequence", "probe", list(range(49))),
    ("cold", "probe", [12]),
    ("reverse", "probe", [36, 12, 36]),
    ("step", "step", [12]),
    ("identity", "identity", [12]),
    ("pan", "pan", [12]),
    ("alt", "alt", [12]),
]


def render(cli, project, numbers, directory):
    subprocess.run([str(cli), "render", str(project), "--allow-shaders", "--frames",
                    ",".join(map(str, numbers)), "--out", str(directory)], check=True)
    receipt = json.loads((directory/"receipt.json").read_bytes())
    frames = receipt["frames"]
    if len(frames) != len(numbers) or receipt.get("diagnostics"):
        raise RuntimeError(f"Check {directory.name} receipt")
    for i, (frame, n) in enumerate(zip(frames, numbers)):
        file = frame["file"]
        if frame.get("diagnostics") or file != f"{i:03d}-f{n:04d}.png":
            raise RuntimeError(f"Unexpected frame in {directory.name}")
        with Image.open(directory/file) as img:
            if img.mode != "RGBA":
                raise ValueError("Transparent RGBA frames required")
            yield np.asarray(img)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cli", type=Path)
    parser.add_argument("output", type=Path, help="new empty location for this run")
    args = parser.parse_args()
    out = args.output.resolve()
    exe = args.cli.resolve(strict=True)
    prepare(out)
    for name in ("probe.nothing", "margin.nothing"):
        if (ROOT/name).read_bytes() != (out/name).read_bytes():
            raise ValueError(f"Scene generator and {name} differ")
    frames = []
    for name, scene, numbers in JOBS:
        frames.extend(render(exe, out/(scene+".nothing"), numbers, out/name))
    save_strip(frames, out/"evidence.png")
    margin = list(render(exe, out/"margin.nothing", range(49), out/"margin"))
    save_strip(margin, out/"margin.png")


def save_strip(frames, path):
    array = np.concatenate(frames, axis=0)
    Image.fromarray(array).save(path)
    if not np.array_equal(np.asarray(Image.open(path)), array):
        raise RuntimeError("Lossless strip round-trip failed")


if __name__ == "__main__":
    main()
