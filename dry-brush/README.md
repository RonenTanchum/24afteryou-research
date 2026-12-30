# Between the hairs

*Ronen Tanchum · 24AfterYou · A dry-brush experiment in Nothing*

When I teach a machine to paint, I keep coming back to a line the brush never drew. A few hairs part. A thread of paper runs through the blue. If that thread moves, has the mark changed shape? If the blue gets lighter, is the same thread still there?

![Two simulated blue brush marks. In the upper one the narrow white channels travel. Below, the channels hold still while the blue changes density.](brush.gif)

*An illustration made from the measurements. The top drawing moves five openings with the measured displacement of one gap, enlarged six times. The bottom drawing uses the measured opacity of the matte. Both use the same synthetic bundle of hairs. The renderer test below supplies the numbers.*

In [a RoboPaintBench experiment](../pigment/FIXED.md), the same two simulated movements could leave two complete arcs or just their beginnings. For [Nothing #214](https://github.com/gridaco/nothing/issues/214), I wanted to isolate something smaller. **Can I move the white inside a mark while keeping its outside edge still?**

**Follow-up · [A little room to move](TAPER.md)** compares eight ways to treat an opening near the edge, including a taper that preserves 86.4% of its travel across 16 seeds. [Watch where the motion pauses](pauses.gif).

## One field, four marks

![Four native N4 tiles. The moving stripe is identical in the two displaced tiles. Only the one without padding loses parts of its top and bottom edges. A graph follows their edge alpha through two seconds.](probe.gif)

*Watch the gold stripe in 02 and 03, then watch the top edge. The graph sums opacity on the first and last rows. The fixed line at 160 is the padded version. Each tile shows the native RGBA output enlarged six times over white.*

I took the two colours and proportions from [the issue](https://github.com/gridaco/nothing/issues/214), cut two transparent rows into the blue and made [the proposed comparison](https://github.com/gridaco/nothing/issues/214#issuecomment-8213194579) with a [small WGSL shader](gap.wgsl). Nothing’s [provisional group shader](https://github.com/gridaco/nothing/blob/df30d0c676121ee2619cc4ddca18409a20f5250f/ncf/spec/filters.md#shaders) lets me sample the assembled artwork before the group mask is applied.

| N4 output at seed 214 | Mean total alpha | Mean edge alpha, max 160 | Mean absolute gap offset |
| --- | ---: | ---: | ---: |
| 01 · Still | 2,400.00 | 160.00 | 0 px |
| 02 · Displaced | 2,343.72 | 110.34 | 0.704 px |
| 03 · Displaced with padding | 2,400.05 | 160.00 | 0.704 px |
| 04 · Opacity only | 1,846.70 | 123.11 | 0 px |

These are arithmetic means over frames 0–47. One fully opaque pixel contributes one unit. I measured the transparent render before adding white for display. An offset is a distance from the original row, independent of how far the gap travelled since the last frame.

**The two displaced interiors matched byte for byte.** In every frame, rows 2–29 were identical in all four RGBA channels. Each version kept every visible pixel inside the mask. Of the three animated tiles, only 03 kept all 160 outer samples opaque throughout. The matte changed how much showed through without moving either opening.

A group mask can cut off a pixel outside the mark. When a sample inside the mark asks for a colour beyond the source, it gets transparency. I extended the actual blue artwork two rows above and below the mask in 03. Both shaders have the same `reach`. That setting extends the region the shader can paint into. The extra blue has to come from the artwork.

## A perfect edge can hide a lost line

I moved the first opening from row 10 to row 1 and replaced the seeded field with a two-part ramp. The left half travels down and the right half travels up. Both start at rest, reach two pixels and return. I kept the two extra rows.

![A close view of the upper eight rows. The right half of the white channel reaches the top, passes the mask and disappears. The edge becomes fully opaque again.](margin.gif)

*The red ticks mark the top of the mask. White remaining is the sum of missing alpha in rows 0–7. Edge alpha still counts the first and last rows of the whole tile. The animation rounds both readouts to whole units.*

| Padded tile | Offset on each half | Edge alpha | Upper opening remaining | Total alpha |
| --- | ---: | ---: | ---: | ---: |
| Frame 0 | 0 px | 160 | 80 of 80 | 2,400 |
| Frame 12 | 1 px | 120 | 80 of 80 | 2,400 |
| Frame 20 | 2 px | 160 | 40 of 80 | 2,440 |

At frame 12 the white on the right reaches row 0. At frame 20 it belongs at row −1. The mask cuts it off. **The outer edge scores exactly as it did at the beginning. Half the opening is gone.**

For my own work, I would ask the artist to identify the white that matters before animating the brush. I would measure what happens to that opening separately from the outline. My next test would keep the source padding and reduce the displacement only as an opening approaches the mask. I’d compare the white it preserves with the movement it takes away.

## Reconstruction

[Main scene](probe.nothing) · [Near-edge scene](margin.nothing) · [Shader](gap.wgsl) · [Main data](metrics.csv) · [Near-edge data](margin.csv)

### Geometry and sampling

Each group has an 80 × 32 geometry mask, one sample per local unit and a 60 × 4 gold band at (10, 14). The main scene leaves rows 10 and 21 transparent, counting from 0. A fully covered reference therefore has 80 × 30 = 2,400 units of alpha. Both colours are assembled before filtering. The field is attached to the group. A camera filter would have a different boundary rule.

[The generator](scene.py) makes four tiles per frame, in left-to-right order 01 through 04. The shader hashes a seed and grid coordinates, then interpolates with a cubic smoothstep every eight columns and eight frames. Time wraps after six grid intervals. Each column gets a vertical source offset `d` rounded to 1/16 of a local unit, bounded by ±2. For this loop the observed range of the reference field was −1.875 to +1.9375.

- **Displacement** samples `source(x, y + d)`, so an opening moves by `−d`. The value of `d` is constant down a column.
- **Matte** uses the same field to multiply all four premultiplied channels by `m = 0.75 − d/8`. It samples the original position.
- **Gap location** uses a seven-row window around each original gap. I divide alpha by the local maximum, subtract from one and take the centre of that deficit. This lets an opening fall between rows. A uniformly lighter column still has its gap in the same place.

### A prediction before the render

For the interior openings, a bare column loses `|d|` units of coverage. Only the first unit can come out of its outermost row. Summing over 80 columns gives these ideal values.

| Case | Total alpha | Edge alpha |
| --- | ---: | ---: |
| Bare | 2,400 − Σ\|d\| | 160 − Σ min(1, \|d\|) |
| Padded | 2,400 | 160 |
| Matte | 30 Σm | 2 Σm |

For the original hard step, `d = −2` on the left and `+2` on the right. This is a separate frame-12 control. The rendered bare tile measured **2,240 / 80** and the padded tile **2,400 / 160**. Both put the gaps at rows 12 and 23 on the left, 8 and 19 on the right. The ideal matte was 1,800 / 120. The rendered matte was 1,802.353 / 120.157 because half opacity was stored as 128/255 on 1,200 pixels.

In the near-edge test, let `r` be the magnitude of the shift on each half. Once `r` exceeds 1, each of the 40 right-hand columns loses `r − 1` of its opening to clipping. For `0 ≤ r ≤ 2` the ideal upper opening is `80 − 40 max(0, r − 1)`. A centroid alone would be undefined where the opening vanishes, so [the second table](margin.csv) counts missing alpha.

### Checks and uncertainty

- **Frame order.** Frame 12 matched across the forward sequence, a fresh request for 12 and the ordered request 36 → 12 → 36. Both copies of 36 matched the forward sequence. Frame 48 matched 0. These were native CLI requests. Interactive player seeking remains untested.
- **Registration.** A three-unit horizontal camera pan followed by an inverse pixel shift restored the entire frame byte for byte. At zero gain all four tiles matched. Seed 215 changed the result at frame 12.
- **Precision.** [An independent CPU calculation](measure.py) compared every alpha sample to linearly interpolated coverage. Over the 48-frame loop the maximum errors were 0.9375 of one 8-bit count for displacement and 0.4921875 for the matte. The largest gap-position error was below 0.004 px. The padded total differed from 2,400 by up to 0.118. Its outer rows were exactly opaque.
- **Scope.** Two complete runs on the same Metal backend produced byte-identical evidence strips. One loop and a second-seed spot check establish a reproducible example for this geometry. The frames are correlated. Curved edges, displacement varying down a column, other backends and physical brush behaviour remain open. Alpha measures image coverage here. No paint transfer, pressure or material consumption was measured.

## Reproduce it

From this directory, use Python with NumPy and Pillow. The recorded runs used Python 3.14.6, NumPy 2.4.3 and Pillow 12.3.0. You can check both tables and all three GIFs without a renderer.

~~~sh
python3 -m pip install numpy==2.4.3 Pillow==12.3.0
python3 measure.py
python3 measure.py --margin
python3 -m unittest -v
~~~

[The main strip](evidence.png) stores 57 decoded 384 × 48 RGBA frames, stacked vertically. Entries 0–48 are consecutive. Entries 49–52 are the fresh and reverse requests. Entries 53–56 are step, zero gain, pan and seed 215. [The CSV](metrics.csv) contains 48 loop frames and two additional comparisons, each with four tiles. Repeated frames and registration controls are checked in code. [The second strip](margin.png) contains frames 0–48 in order. Both strips include the loop seam. Neither GIF colours nor the brush illustration enter the analysis.

To rerender, use the Nothing CLI. I used [the macOS arm64 runtime 0.9.11](https://www.npmjs.com/package/@nothing-sdk/runtime-darwin-arm64/v/0.9.11) on Metal, built from [df30d0c](https://github.com/gridaco/nothing/commit/df30d0c676121ee2619cc4ddca18409a20f5250f). The executable SHA-256 was `9e928548670c95d439560df5a8f79d284657bedda7f8ceb681a01c7a4b19bb26`. Review [the shader](gap.wgsl) first. [The runner](render.py) opts into shader execution for these scenes and needs a new output directory.

~~~sh
python3 render.py /path/to/nothing run
python3 measure.py run/evidence.png
python3 measure.py run/evidence.png --margin
python3 measure.py run/evidence.png --csv > rerun.csv
python3 measure.py run/evidence.png --margin --csv > rerun-margin.csv
~~~

Exact comparison includes RGBA hashes in the main CSV. For a different backend, inspect the numeric differences as well as the hashes. [The tests](test_measure.py) pin the decoded strips and check that deliberate mask, edge and ordering errors are caught.

Run `python3 plates.py` to redraw the three animations from the archived samples. [The drawing code](plates.py) composites over white for display and uses a shared palette per GIF. Each loop shows frames 0–47 over two seconds. GIF timing uses 40 and 50 ms delays to average 24 fps. Fonts may change the lettering. macOS system fonts or DejaVu Sans, Serif and Mono are supported.

[Back to the research](../) · [The Painter’s Protocol](../PAINTER.md) · [Nothing’s shader examples](https://github.com/gridaco/nothing/tree/main/ncf/examples/shaders)
