"""Draw two silent two-second loops from the archived N4 samples.

The first plate enlarges actual pixels. The second is an original drawing
driven by the measured motion and opacity. Neither GIF is used for scoring.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont

from measure import ROOT, centres, margin_rows, read_strip, tiles, verify

PAPER = "#ffffff"
INK = "#172939"
RUST = "#be4626"
JADE = "#00756b"
GREY = "#50616b"
RULE = "#d1d9dc"
DURATIONS = [40, 40, 40, 50, 40, 40] * 8


@lru_cache(None)
def font(size, face="sans"):
    mac = Path("/System/Library/Fonts")
    family, fallback = {
        "serif": ("Supplemental/Georgia.ttf", "DejaVuSerif.ttf"),
        "italic": ("Supplemental/Georgia Italic.ttf", "DejaVuSerif-Italic.ttf"),
        "mono": ("Menlo.ttc", "DejaVuSansMono.ttf"),
        "sans": ("Helvetica.ttc", "DejaVuSans.ttf"),
    }[face]
    return ImageFont.truetype(str(mac/family) if (mac/family).exists() else fallback, size)


def title(height, name, note):
    art = Image.new("RGB", (1120, height), PAPER)
    pen = ImageDraw.Draw(art)
    pen.text((52, 36), name, INK, font(45, "serif"), "lt")
    pen.text((1068, 72), note, GREY, font(19, "mono"), "rs")
    pen.line((52, 105, 1068, 105), RULE, 2)
    return art


def composite(tile):
    rgba = tile.astype(float)/255
    rgb = 1 + (rgba[..., :3]-1)*rgba[..., 3:]
    return Image.fromarray(np.rint(255*rgb).astype("uint8"))


def comparison(samples):
    base = title(815, "Where does the edge go?", "N4    /    SEED 214")
    pen = ImageDraw.Draw(base)
    labels = ["Still", "Displaced", "Displaced with padding", "Opacity only"]
    colors = [INK, RUST, JADE, INK]
    places = [(52, 167), (588, 167), (52, 426), (588, 426)]
    for i, ((x, y), label) in enumerate(zip(places, labels)):
        pen.text((x, y-18), f"0{i+1}", colors[i], font(21, "mono"), "ls")
        pen.text((x+50, y-18), label, colors[i], font(27), "ls")

    # Track only the two displaced cases. Each series ends at the seam.
    series = samples[:, 1:3, :, :, 3][:, :, [0, -1]].sum(axis=(2, 3))/255
    pen.line((52, 649, 1068, 649), RULE, 2)
    pen.text((52, 689), "Edge alpha", INK, font(27, "serif"), "ls")
    pen.text((52, 725), "Top + bottom rows", GREY, font(21), "ls")
    pen.text((52, 761), "02", RUST, font(21, "mono"), "ls")
    pen.text((95, 761), "vs", GREY, font(19), "ls")
    pen.text((133, 761), "03", JADE, font(21, "mono"), "ls")
    for x, t in [(344, "0 s"), (705, "1 s"), (1065, "2 s")]:
        pen.text((x, 801), t, GREY, font(17, "mono"), "ms")
    xp = np.linspace(344, 1065, 49)
    curves = 768 - (np.vstack((series, series[:1]))-80)*1.10
    for level in (160, 120, 80):
        y = 768 - (level-80)*1.10
        pen.text((323, y), str(level), GREY, font(18, "mono"), "rm")
        pen.line((344, y, 1065, y), RULE)
    for j, color in enumerate((RUST, JADE)):
        pen.line(list(zip(xp, curves[:, j])), color, 4, joint="curve")
    for frame, batch in enumerate(samples):
        art = base.copy()
        for tile, pos in zip(batch, places):
            art.paste(composite(tile).resize((480, 192), Image.Resampling.NEAREST), pos)
        pen = ImageDraw.Draw(art)
        x = xp[frame]
        pen.line((x, 667, x, 773), GREY, 2)
        for y, color in zip(curves[frame], (RUST, JADE)):
            pen.ellipse((x-8, y-8, x+8, y+8), color, PAPER, 2)
        yield art


W, H = 1016, 212


def bristles():
    """A curved bundle of ink tracks with dry ends and open grain."""
    rng = np.random.default_rng(241)
    y, x = np.mgrid[0:H, 0:W].astype("float32")
    x /= W-1

    def noise(n, m):
        z = rng.standard_normal((n, m)).astype("float32")
        return np.asarray(Image.fromarray(z).resize((W, H), Image.Resampling.BICUBIC))

    def sat(z):
        return z.clip(0, 1)

    axis = 108 + 26*np.cos(5.7*x+.85) - 22*(x-.5)
    radius = 70 + 12*np.sin(5*x) - 17*x
    v = (y-axis)/radius
    # Vary the length and density across the bundle, with strays at the tip.
    def fibres(q, n):
        return np.interp(q, np.linspace(-2, 2, n), rng.normal(size=n)).astype("float32")

    u = v + .036*np.sin(5*v+10*x) + .022*np.cos(11*v-7*x)
    u += .004*noise(15, 14)
    fine = fibres(u, 705)
    hairs = fibres(u, 294)
    tufts = fibres(u, 53)
    grain = noise(H, W)
    drag = noise(144, 35)
    start = .038 + .014*tufts + .01*hairs + .01*v
    end = .87 + .044*hairs + .038*tufts - .043*v*v + .063*v
    density = 1.1 + .22*grain + .32*drag + .37*fine + .28*hairs + .24*tufts
    density -= .9*x**2 + .39*v*v
    footprint = sat((x-start)*160) * sat((end-x)*16) * sat((.985-abs(u))*18)
    footprint *= sat(120*np.minimum(x, 1-x))
    load = sat(density*1.6)*footprint
    # Bands of ultramarine, deep indigo and a trace of cold blue at the edges.
    depth = sat(.44 + .21*hairs + .12*fine + .12*drag + .14*tufts - .14*x)
    blue = np.array([19, 90, 193], dtype="float32")
    dark = np.array([9, 23, 65], dtype="float32")
    pigment = blue + depth[..., None]*(dark-blue)
    # Narrow clear paths between bundles, expressed in output pixels.
    tracks = []
    for centre, width, phase in [(-.54, 2.7, .8), (-.29, 1.3, 3), (.14, 4.1, 2),
                                 (.32, 1.6, 5), (.68, 2.2, 1)]:
        path = (u-centre)*radius + 3*np.sin(11*x+phase)
        breadth = width*(.82+.46*np.sin(19*x+phase)+.16*noise(4, 40))
        tracks.append((path, breadth))

    def draw(shift, opacity):
        ink = load.copy()
        for path, breadth in tracks:
            # Keep the footprint unchanged. Only openings between hairs travel.
            ink *= sat(abs(path-shift) - breadth + .5)
        picture = 255 + (pigment-255)*(ink*opacity)[..., None]
        return Image.fromarray(np.rint(picture).astype("uint8"))

    return draw


def gestures(samples):
    base = title(725, "Between the hairs", "BRUSH STUDY    /    SIMULATION")
    pen = ImageDraw.Draw(base)
    for y, number, name in ((151, "01", "The gaps move"), (430, "02", "The opacity changes")):
        pen.text((52, y), number, RUST, font(21, "mono"), "ls")
        pen.text((102, y), name, INK, font(28, "italic"), "ls")
    pen.line((52, 673, 1068, 673), RULE, 2)
    pen.text((52, 705), "Measured motion enlarged 6×", GREY, font(20), "ls")
    pen.text((1068, 705), "24AfterYou", GREY, font(20, "serif"), "rs")
    paint = bristles()

    def expand(values):
        return np.interp(np.linspace(0, 79, W), np.arange(80), values).astype("float32")

    for _, _, padded, matte in samples:
        shift = centres(padded[..., 3]/255)[0] - 10
        opacity = matte[0, :, 3]/255
        art = base.copy()
        art.paste(paint(expand(shift)*6, 1), (52, 168))
        art.paste(paint(0, expand(opacity)), (52, 447))
        yield art


def at_margin(frames):
    base = title(565, "How much white survives?", "N4    /    ROWS 0–7")
    pen = ImageDraw.Draw(base)
    pen.text((80, 154), "Before displacement", INK, font(26), "ls")
    pen.text((1040, 154), "80 / 80", GREY, font(24, "mono"), "rs")
    pen.text((80, 333), "Displaced with padding", INK, font(26), "ls")
    pen.text((80, 504), "Edge alpha", GREY, font(24), "ls")
    pen.text((1040, 504), "White remaining", GREY, font(24), "rs")
    pen.line((80, 539, 1040, 539), RULE, 3)
    for t, (frame, row) in enumerate(zip(frames[:48], margin_rows(frames))):
        art = base.copy()
        pen = ImageDraw.Draw(art)
        for i, y in ((0, 174), (2, 353)):
            crop = composite(tiles(frame)[i, :8]).resize((960, 96), Image.Resampling.NEAREST)
            art.paste(crop, (80, y))
            for x in (60, 1046):
                pen.line((x, y, x+14, y), RUST, 3)
        pen.text((1040, 333), f"±{row['shift']:.3f} px", GREY, font(22, "mono"), "rs")
        pen.text((240, 504), f"{float(row['edge_sum']):.0f} / 160",
                 JADE, font(26, "mono"), "ls")
        pen.text((812, 504), f"{float(row['reserve']):.0f} / 80",
                 RUST, font(26, "mono"), "rs")
        pen.line((80, 539, 80+20*t, 539), RUST, 3)
        yield art


def save_loop(frames, path):
    frames = list(frames)
    # A shared palette avoids colour shimmer between successive drawings.
    swatches = Image.new("RGB", (1120, frames[0].height*4))
    for j, f in enumerate(frames[::12]):
        swatches.paste(f, (0, j*f.height))
    colors = [PAPER, INK, GREY, RUST, JADE, RULE, "#234458", "#ffd879"]
    fixed = [v for color in colors for v in ImageColor.getrgb(color)]
    tones = swatches.quantize(112, dither=Image.Dither.NONE).getpalette()[:336]
    palette = Image.new("P", (1, 1))
    palette.putpalette(fixed + tones + [255]*(768-len(tones)-len(fixed)))
    indexed = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    for page in indexed:
        lut = page.getpalette()
        for i in range(0, len(lut), 3):
            if min(lut[i:i+3]) >= 248:
                lut[i:i+3] = [255]*3
        page.putpalette(lut)
    indexed[0].save(path, save_all=True, append_images=indexed[1:], duration=DURATIONS,
                    loop=0, optimize=True, disposal=1)


if __name__ == "__main__":
    raw = read_strip(ROOT/"evidence.png")
    verify(raw)
    samples = np.stack([tiles(frame) for frame in raw[:48]])
    save_loop(comparison(samples), ROOT/"probe.gif")
    save_loop(gestures(samples), ROOT/"brush.gif")
    save_loop(at_margin(read_strip(ROOT/"margin.png", 49)), ROOT/"margin.gif")
