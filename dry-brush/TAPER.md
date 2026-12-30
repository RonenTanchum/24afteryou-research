# A little room to move

*Ronen Tanchum · 24AfterYou · Dry brush in Nothing, study II*

A hand can slow down just before the edge of a painting. I wanted to teach that small hesitation to a brush on screen. How much of the movement could I keep if the white line between the hairs had to survive?

![Two blue brush drawings driven by the same measured field. A global reduction makes the top mark quieter. A taper lets the lower openings travel farther.](ease.gif)

*Drawing study. The two bundles use the same synthetic hairs. I enlarged the measured motion of the upper gap at seed 214 by 10× and applied it to five openings. The percentages refer to the 16-seed experiment below.*

**I’d start with the smooth taper when the drawing is fixed and the white may touch the edge.** It kept 86.4% of the gap’s travel and 91.6% of its mean distance from home. The gap retained its white in every column to within one 8-bit alpha count. I’d make a different choice if the blue has to surround it.

[Study I](README.md) · [Original challenge on Nothing #214](https://github.com/gridaco/nothing/issues/214#issuecomment-8213553688) · [Preview scene](taper.nothing) · [Shader](taper.wgsl) · [Results by seed](taper.csv)

## Is the white still inside the mark?

![The same two-pixel excursion under four treatments. Free motion loses half the line. Tapering keeps the white but brings it to the edge. Only the last two keep an opaque rim.](rim.gif)

*Native N4 output, upper six rows enlarged 12×. The marks at the sides locate the mask. The readout counts white in the upper eight rows and rounds to whole pixels.*

In the [first experiment](README.md#a-perfect-edge-can-hide-a-lost-line) the right half of a line went straight through the mask. I replayed that movement here. At frame 20, the first version has 40 of its original 80 units of white. All seven alternatives keep 80. Look closely at the second version. On the right, the opening joins the white of the page.

If an opening must stay enclosed, starting it on row 3 instead of row 1 gave it room for the entire two-pixel excursion and a solid rim. **That changes the drawing.** Keeping the original starting row and blocking outward motion gave me the same solid rim at the cost of about half the travel. These tests check the top row and the amount of white in each column. They do not establish that an opening stays connected along its length.

## What happens to the rhythm?

![Native crop for hard cap, smooth taper and a taper with a moving tip. Small ticks indicate a pause in a column where the inner gap still moves. A time plot compares the pause rates.](pauses.gif)

*The strips and ticks show seed 214. The graph pools 16 seeds at each transition. Labels pool all active transitions. The two-second loop includes the step back to frame 0.*

I drove two transparent lines with the same field. One starts a pixel from the top. The other starts on row 21, well away from the mask. The inner line in the unrestricted render tells me how far the upper line would have travelled with room to spare.

| Treatment | Upper travel kept | Pauses while reference moved | Direction changes | Top row always opaque |
| --- | ---: | ---: | ---: | :---: |
| Free displacement | — | — | — | No |
| Half displacement everywhere | 50.0% | 0% | 4,986 | No |
| Halve only outward motion near the edge | 74.7% | 0% | 4,986 | No |
| Hard cap at one pixel | 88.3% | 12.20% | 4,942 | No |
| Smooth taper | 86.4% | 2.86% | 4,978 | No |
| Taper with a moving tip | 84.3% | 0.004% | 4,986 | No |
| Block outward motion near the edge | 49.4% | 47.79% | 4,296 | Yes |
| Redraw the opening two rows deeper | 100.0% | 0% | 4,986 | Yes |

The free version lost more than one alpha count of white in 8,119 of 61,440 column samples. In three the gap vanished entirely. A clipped gap has a biased centre, and an absent one has no centre. I left those motion scores blank. All seven alternatives kept each column within one count of the original opening. Only the global reduction halved the inner gap’s movement too.

**The cap travelled farther and stopped more often.** The smooth taper gave up 1.9 percentage points of travel and cut pauses from 6,078 to 1,424 out of 49,829 moving reference steps. Across individual seeds, the cap kept 80.5–95.5% of travel and the smooth taper kept 78.9–93.3%.

### A pause depends on how closely you look

After seeing the first seven treatments I added an eighth. I let the taper end with one fifth of its original slope so it could keep moving right up to the limit. This exploratory version kept 75.9–92.0% of travel across seeds. I used the same seeds to evaluate it.

| Motion counted as a pause | Hard cap | Smooth taper | Moving tip |
| --- | ---: | ---: | ---: |
| Exactly zero | 6,078 | 365 | 0 |
| Below 0.005 px | 6,078 | 786 | 0 |
| Below 0.010 px | 6,078 | 1,424 | 2 |
| Below 0.020 px | 6,078 | 3,065 | 3,827 |

All rows use the same 49,829 active reference steps. At 0.020 px, the order of the two tapers reverses. A tiny change in alpha can move the measured centre without a viewer noticing. My next question for a viewer would be *where did the brush hesitate?* I would play the two versions at their intended scale, hide the labels and randomise the order.

## How the test works

The [scene generator](taper_run.py) uses the original 80 × 32 mask, a gold band, a ±2 px vertical field and a grid of 1/16 px before tapering. A positive source offset `d` moves the opening up. The first run showed up to 8 counts of unintended alpha loss at the lateral edges of the transition band in the seeded loops and 9 in the ramp. I extended the blue and its openings two pixels past both sides for every treatment, in addition to the original top and bottom padding. The transition band then stayed opaque. The final runs used this same input throughout.

The [shader](taper.wgsl) applies the limited offset to the upper opening, blending back to the original field with `smoothstep(4, 10, y)` in solid blue. It uses the authored location of the gap. It cannot discover openings in arbitrary artwork.

- The **cap** uses `min(d, 1)`. The **rim guard** uses `min(d, 0)`.
- The **smooth taper** passes offsets through 0.5 unchanged. Above 0.5 it uses `1 − 0.5 ((2 − d) / 1.5)³`. The slope falls continuously from 1 to 0.
- The **moving tip** passes offsets through 0.625 unchanged. A quadratic joins it to `0.6 + 0.2d` at 0.875. Both tapers end at 1 when `d = 2`.

[The scorer](taper_score.py) sums missing alpha across rows 0–7 and 17–24. The centre is the row average weighted by that deficit. Travel sums absolute changes in centre over each 48-frame cycle. Offset averages absolute distances from the authored row. Both are divided by their respective inner-reference totals. Pooling combines columns without joining the ends of different seeds. Direction changes count sign reversals around each loop after dropping steps below 0.01 px. A pause means an upper step below 0.01 px when the reference moved at least that far.

The ramp is a separate control. The table pools seeds 214–229, 80 columns and 48 frames at 24 fps. These correlated samples describe this fixture on one renderer. The measurements concern image alpha and motion. Expressiveness is an artistic judgement. There was no physical brush or audience test.

## Replay

Use the [same Python dependencies and native N4 0.9.11 build](README.md#reproduce-it) as study I. From this directory the stored evidence is enough for the first three commands.

~~~sh
python3 taper_score.py
python3 -m unittest -v test_taper
python3 taper_plates.py
~~~

[The atlas](taper.png) stores 49 RGBA frames in a 7 × 7 grid, left to right. Every frame contains the two-half ramp followed by the 16 seeds. Columns follow `MODES` in [taper_run.py](taper_run.py). [The CSV](taper.csv) includes every treatment, the separate ramp and pooled results. [The animation code](taper_plates.py) adds labels and composites over white after scoring.

To rerender, review [the shader](taper.wgsl) first. The runner enables shaders for these scenes. Supply a fresh output directory.

~~~sh
python3 taper_run.py /path/to/nothing run-taper
python3 taper_score.py run-taper/taper.png
python3 taper_score.py run-taper/taper.png --csv > rerun.csv
~~~

Two full runs on Metal gave byte-identical atlases. The CLI matched frame 12 in sequence, alone and after frame 36. Frame 48 matched frame 0. The independent alpha model differed by at most 1.375 counts per pixel. The standalone [two-row preview](taper.nothing) contains just the ramp and seed 214. Its smaller viewport differed from the full render by up to one alpha count at frames 0, 12, 20 and 36. The full atlas is the measurement source.

[Back to 24AfterYou](../)
