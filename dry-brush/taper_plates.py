"""Two enlarged N4 comparisons and a drawing animated from measured positions."""
import numpy as np
from PIL import Image, ImageDraw

from plates import (GREY, INK, JADE, PAPER, RULE, RUST, W, bristles, composite,
                    font, save_loop, title)
from taper_score import ROOT, load_tiles, pool, summarise, track, velocity


def detail(art, tile, y):
    pen = ImageDraw.Draw(art)
    picture = composite(tile[:6]).resize((960, 72), Image.Resampling.NEAREST)
    art.paste(picture, (80, y))
    for x in (59, 1047):
        pen.line((x, y, x+14, y), RUST, 3)


def boundary(data):
    base = title(783, "The last pixel", "N4    /    UPPER SIX ROWS")
    pen = ImageDraw.Draw(base)
    pen.text((80, 149), "Two halves moving in opposite directions", GREY, font(23), "ls")
    pen.text((1040, 149), "White remaining", GREY, font(23), "rs")
    labels = [(0, "Free displacement"), (3, "Smooth taper"), (5, "Keep the rim opaque"),
              (6, "Start two rows deeper")]
    for t, row in enumerate(data[:, 0]):
        art = base.copy()
        pen = ImageDraw.Draw(art)
        for i, (j, label) in enumerate(labels):
            y = 217+137*i
            detail(art, row[j], y)
            amount = (255-row[j, :8, :, 3]).sum()/255
            pen.text((80, y-17), label, INK, font(27, "serif"), "ls")
            pen.text((1040, y-17), f"{amount:.0f} / 80",
                     RUST if amount < 79.5 else JADE, font(23, "mono"), "rs")
        pen.line((80, 749, 1040, 749), RULE, 3)
        pen.line((80, 749, 80+20*t, 749), RUST, 3)
        yield art


def pauses(batch, mode, threshold=.01):
    ref = track(batch[:, 0, ..., 3], 17, 21)[1]
    y = track(batch[:, mode, ..., 3], 0, 1)[1]
    active = abs(velocity(ref)) >= threshold
    return active & (abs(velocity(y)) < threshold), active


def timing(data):
    base = title(944, "When the gap pauses", "N4    /    SEED 214")
    pen = ImageDraw.Draw(base)
    methods = [(4, "Hard cap", RUST), (3, "Smooth taper", JADE),
               (7, "Taper with a moving tip", "#514592")]
    both = pool(data)
    marks, series = [], []
    x = np.arange(49)*19+125
    for i, (j, name, color) in enumerate(methods):
        pen.text((80, 154+i*155), name, color, font(29, "serif"), "ls")
        marks.append(pauses(data[:, 1], j)[0])
        stopped, active = pauses(both, j)
        pct = 100*stopped.sum()/active.sum()
        rate_text = f"{pct:.1f}%" if pct >= .1 else f"{pct:.3f}%"
        pen.text((1040, 154+i*155), rate_text + " paused across 16 seeds",
                 color, font(22), "rs")
        rate = 100*stopped.sum(1)/active.sum(1)
        series.append(875-6*np.r_[rate, rate[0]])
    pen.text((80, 600), "Ticks mark columns that pause while the inner gap moves.",
             GREY, font(23), "ls")
    pen.line((52, 621, 1068, 621), RULE, 2)
    pen.text((80, 667), "Pauses per transition", INK, font(27, "serif"), "ls")
    pen.text((1040, 667), "16 SEEDS", GREY, font(20, "mono"), "rs")
    for rate in (0, 10, 20, 30):
        y = 875-6*rate
        pen.text((110, y), f"{rate}%", GREY, font(18, "mono"), "rm")
        pen.line((125, y, 1037, y), RULE)
    for xx, label in zip(x[::24], ("0 s", "1 s", "2 s")):
        pen.text((xx, 915), label, GREY, font(19, "mono"), "ms")
    for curve, (_, _, color) in zip(series, methods):
        pen.line(list(zip(x, curve)), color, 4, joint="curve")
    for t, row in enumerate(data[:, 1]):
        art = base.copy()
        pen = ImageDraw.Draw(art)
        pen.line((x[t], 694, x[t], 883), GREY, 2)
        for i, (j, _, color) in enumerate(methods):
            y = 174+155*i
            detail(art, row[j], y)
            for xx in 86+12*np.flatnonzero(marks[i][t]):
                pen.line((xx, y+76, xx, y+88), color, 5)
            yy = series[i][t]
            pen.ellipse((x[t]-8, yy-8, x[t]+8, yy+8), color, PAPER, 2)
        yield art


def brush_study(data):
    base = title(725, "A little room to move", "ILLUSTRATION    /    SEED 214")
    pen = ImageDraw.Draw(base)
    paint = bristles()
    scores = list(summarise(pool(data), "pooled"))
    shifts = []
    for i, (j, label) in enumerate([(1, "Half the displacement everywhere"), (3, "Ease into the edge")]):
        y = 151+280*i
        pen.text((52, y), label, INK, font(28, "italic"), "ls")
        pct = float(scores[j]["travel_pct"])
        pen.text((1068, y), f"{pct:.1f}% travel", GREY, font(22, "mono"), "rs")
        shifts.append(track(data[:, 1, j, ..., 3], 0, 1)[1])
    pen.line((52, 673, 1068, 673), RULE, 2)
    pen.text((52, 705), "Motion enlarged 10×", GREY, font(20), "ls")
    pen.text((1068, 705), "Travel measured across 16 seeds", GREY, font(20), "rs")
    for t in range(48):
        art = base.copy()
        for k, yy in enumerate(shifts):
            shift = np.interp(np.linspace(0, 79, W), np.arange(80), yy[t])
            art.paste(paint(10*shift.astype("float32"), 1), (52, 168+280*k))
        yield art


if __name__ == "__main__":
    samples = load_tiles(ROOT/"taper.png")
    for name, draw in [("rim", boundary), ("pauses", timing), ("ease", brush_study)]:
        save_loop(draw(samples), ROOT/(name+".gif"))
