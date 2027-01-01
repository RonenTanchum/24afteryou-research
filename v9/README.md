# Where the sky turns

*Duration · V9 · Ronen Tanchum · High Mountain Ridges · One composition, simulated acrylic*

I can give the plotter the outline of a mountain. The harder instruction is where to let go of it. **How far into the sky should a brush remember the slope?**

![Rust-coloured turns appear beside the peaks and cloud openings, then give way to horizontal lines.](turn.gif)

*The 139 new strokes appear in relative drawing order. The surroundings are held still. Colour, line weight and timing are illustrative. Support strokes are hidden.*

**Next experiment** · [Teaching the brush to anticipate a gap](anticipation/). I followed a light streak through a second pass and tried changing the width of the mark before the brush reached it.

## Try it before reading the numbers

[Download the offline viewer](https://github.com/RonenTanchum/24afteryou-research/raw/refs/heads/main/v9/index.html) · [Get a ZIP of the research repo](https://github.com/RonenTanchum/24afteryou-research/archive/refs/heads/main.zip) · [Read the essay](https://ronentanchum.substack.com/p/the-white-between-two-leaves)

Save `index.html` and open it in a browser. If you see source text, use the ZIP, unzip it and open `v9/index.html`. All nine views work locally. No installation, uploads or tracking.

1. Start at the left peak in **01**. Move the divider back and forth with your finger or the arrow keys on the slider. Where does your eye leave the ridge? Does a border appear?
2. Switch to **03** for the drawing, **04** for the starts and **05** for nominal brush compression. The contour study traded 216 short sections for 43 longer ones. Look for the small notches a longer pull might skip.
3. Turn on **Sky window** in **06**. Find the marks that cross one another. In **07** and **08**, watch what happens when the same drawing has to live on a finite supply of paint. **09** replays the turns.

## A second visit

![Two maps alternate. The same 58,276 sky cells are reached while the number with repeated visits rises from 48,778 to 51,742.](visits.gif)

A brush can come back to exactly the same piece of paper and change everything about it. It can close a streak of light. It can drag colour across a half-dry edge. In this simulation I can count the return. I still have to paint the mark to find out what the return does.

The later V9 plans include 945 support strokes. I held the revised contact rule constant, added 139 turning strokes and trimmed 220 sweeps. The total went from 6,728 to 6,867 strokes. That adds 29 pickups and about **46 minutes of estimated motion**. The images assume enough paint.

| Assumed width | Sky cells reached in both plans | Visited once before → after | Net increase in cells visited twice or more |
| --- | ---: | ---: | ---: |
| 6 mm | 58,122 | 17,678 → 13,272 | 4,406 |
| 7.5 mm | 58,276 | 9,498 → 6,534 | 2,964 |

At each width, **zero cells were gained or lost** in the sampled sky. This is local. Across the full sheet, the 6 mm model gains 19 and loses 5. A visit means a distinct Deep Ink path passes within half the stated width of a 1 mm cell centre. Even a tapered endpoint counts. The 620 × 95 mm window contains 58,900 centres. A white map cell can contain another pigment.

In **02**, the contact change alone keeps all 3,331 Deep Ink paths fixed. Median peak compression rises from 5.29 to 6.23 mm. In 1,254 paths the revised peak rounds to 7 mm. These values describe a planned displacement. Actual force, wet width and film thickness remain unknown.

## How quickly does the sky forget?

| Distance to the nearest contour | Earlier sweeps | New turns | Closer to the tangent |
| --- | ---: | ---: | ---: |
| 0–8 mm | 38.0° | 13.2° | 24.8° |
| 8–16 mm | 33.0° | 19.3° | 13.7° |
| 16–24 mm | 30.0° | 22.3° | 7.7° |
| 24–32 mm | 32.0° | 30.6° | 1.4° |

I sampled the 2,665 new segments within 32 mm of the contour, including cloud edges. At each midpoint I compared the turn and the local earlier direction to the same nearest tangent. The control averages earlier sweep directions within 8 mm, doubling angles before averaging to treat reversal as equivalent. I weighted by length and required a resultant of at least 0.5. All 2,665 passed. The 40 segments beyond the band are separate in the table.

Across the band the mean improvement is 11.73°. Using 6 or 12 mm for the neighbourhood gives 11.75° or 11.65°. This measures the selected turns. The whole sky could still feel too rigid.

Try moving the brightness threshold in **01**. At 90, the turning version has **0.68 percentage points more** dark sky. At 120 it has **0.14 points less**. I can change which painting wins by moving a slider without moving a single hair of the brush.

## A different experiment with the same mountain

![Three fixed-path sky proofs alternate between the V8 schedule, shorter V9 loads, and a V9 model with limited supply.](loads.gif)

Here I kept the earlier 5,956 strokes fixed. With a provisional 240 mm fade model, increasing pickups from 482 to 724 moves the share of dark sky from 53% to 94%. Limiting the modelled pigment supply brings it back to 64%. The schedule costs roughly 3 hours 37 minutes more in the motion estimate. The assumed fade and quantity of usable paint still need a physical test. None of these percentages measures acrylic deposited.

The two experiments use different grids. Brightness is 0.2126 R + 0.7152 G + 0.0722 B on encoded 8-bit RGB, with a strict less-than test. The fixed study samples 58,805 pixels. The later one samples 139,138 centres inside the nominal window. Compare within a family. GIFs are cropped and colour-reduced for display. Scores come from the full-resolution proofs.

## What I would teach V9 next

- **Keep a record of returns.** Alongside reach, record the time between neighbouring visits. A second touch five seconds later and one after the paint dries can share the same overlap count.
- **Give the white a vote.** Before painting, trace the openings to keep. Compare the same crest with and without turns on matched sheets, alternating order. After drying, register the sheets, score closures and mark anything smaller than the alignment uncertainty as unresolved. Ask viewers to trace the movement before revealing which version they saw.
- **Test the load independently.** Start with matched strips and fixed drying time. Record distance to the first break, retaining unbroken strips as lower bounds. Measure batch mass with an evaporation control. A darkness score alone cannot tell me when to reload.

I would keep the turns if the gesture carries beyond the peak and the openings I care about survive. An outline that reads as a halo would send me back to the drawing, even if its angle score improved. These tests are proposed. There is no physical V9 result here.

## Check the arithmetic

Run `python3 v9/check.py` from the repository root. It checks the published summaries and the embedded brightness series with the standard library. It cannot reconstruct the motion plan or simulate paint.

[Visits](overlap.csv) · [Angles](directions.csv) · [Deep Ink contact](deep-ink.csv) · [Plan totals](versions.csv) · [Brightness](thresholds.csv) · [Checks](check.py)

In the tables, `single` uses the revised contour, `pressure` changes contact and `mixed` adds the turns. In the earlier study, `v8`, `v9` and `supply` correspond to `v8-reach`, `v9-reach` and `v9-limited`. The public edition contains raster illustrations and summary measurements. Studio software, motion files and calibration records stay private.

[The Painter’s Protocol](../PAINTER.md) · [Earlier studies](../STUDIES.md) · [Back to 24AfterYou](../README.md)
