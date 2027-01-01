# Teaching the brush to anticipate a gap

*Room for the brush · Duration · Ronen Tanchum · A simulation on one drawing of High Mountain Ridges*

I can see a narrow opening before my hand gets there. How early does the brush need to know?

![A single 98-pixel streak alternates between two timing choices. Teal survives. Rust shows the part covered by the added pass.](streak.gif)

*One light streak in the lower left of the sky. The first timing preserves 77 of 98 pixels. Starting the same narrowing 2 mm earlier preserves 89. I chose this detail after the run to make the difference visible.*

[Download the interactive simulator](https://github.com/RonenTanchum/24afteryou-research/raw/refs/heads/main/v9/anticipation/index.html) · [Download the repository ZIP](https://github.com/RonenTanchum/24afteryou-research/archive/refs/heads/main.zip) · [Read the essay](https://ronentanchum.substack.com/p/the-white-between-two-leaves)

Save the HTML file and open it locally in a browser. If you see code in the browser, use the ZIP and open `v9/anticipation/index.html` after extraction. The simulator explores 960 precomputed scenarios offline.

1. Choose **Replay the 98-pixel test**, then **Narrow earlier**. Both versions keep the same path length. Watch the upper edge of the streak.
2. Choose **All turns**. Change the wetness half-life and give the ground 20 minutes to dry. What happens to the smallest opening?
3. Choose **Empty**. Every opening survives. How much movement reaches the painting?

## The shape of a second touch

In [Where the sky turns](../) I added 139 turns to bring the rhythm of the mountain into the sky. The plans also differed in their underlying strokes. Here I held the earlier simulated image still and laid the turns over it. I could then ask what changing the timing of that second touch might do.

![Six treatments of the same simulated gesture, from the complete turns to progressively more space around the light streaks.](turns.gif)

*Rust indicates retained movement. This animation cycles through alternatives. The order and duration of the frames have no relation to painting time.*

| Treatment | Turning length kept | Directional contrast | Light streak pixels kept |
| --- | ---: | ---: | ---: |
| All turns | 100% | 89.1% | 55.20% |
| Skip whole strokes | 20.9% | 13.9% | 99.94% |
| Shorten locally | 49.4% | 39.9% | 100% |
| Narrow at the gap | 58.8% | 46.2% | 100% |
| Narrow in advance | 58.8% | 45.0% | 100% |
| Give more space | 50.1% | 37.8% | 100% |

This centred comparison assumes a ten-minute wetness half-life, 120 mm pigment reach and enough paint for all the turns. The delayed brush holds on to some of its earlier width for 2 mm. In this model, asking it to gather 2 mm ahead is a way to give it time. That distance is an assumption to test on a real mark.

![Complete and early-narrowing gestures over the same ridge, with enlarged maps of protected and lost streaks.](comparison.png)

**58.8% is a distance.** The early version keeps 3.184 of the original 5.414 metres across parts of 117 turns. They become 132 pieces. A line that breaks in two may lose something that a ruler misses.

I also counted how far each turn departs from the earlier local sweep. Each length contributes in proportion to the absolute sine of the angle between the two directions, the fraction of width remaining and available pigment. The denominator is the full unfaded gesture. Under matched fading, 45.0 divided by 89.1 gives about **50.5% of the directional contrast**. Neither measure can tell me which version you prefer.

## Where timing mattered

The two timings look equally good in the centred comparison. I tried a wider footprint and shifted the registration. Of 128 combinations, narrowing on arrival passed **104**. Starting the change earlier passed **128**. At a stricter threshold for visible disturbance the figures were 92 and 128. The 98-pixel animation uses one wider case, shifted down 1.5 mm with a ten-minute half-life and 120 mm reach. At that setting 99.41% of all the light streak pixels survive even with the later start. A single streak is much easier to damage than the average suggests.

- **Drying.** With all the turns in place, a 20-minute pause before the block takes streak survival from 55.20% to 55.58% in the centred comparison. The pause acts on the ground. Turns painted close together can still meet.
- **Depletion.** Reducing reach from 240 to 80 mm takes the early version from 49.62% to 37.30% of unfaded directional contrast. Transfer weakens as the brush travels. The stock control separately limits the total length budget for this block. No cup volume or drying rate was measured.

### What the numbers protect

The earlier image supplied four at-risk near-white regions at the sheet edges and 123 lighter streaks within the dark sky. The streaks are grey-blue. I cannot tell from a render which parts would be bare paper. The 77 interior highlights in a separate check were all more than 8 mm from the new turns.

The masks use eight-connected groups of at least 15 pixels within 32 mm of a contour, with at least one pixel within 6.5 mm of a turn. Near-white requires all channels above 225. Lighter streaks require brightness between 65 and 170, red below green and channel range below 48. Brightness uses weighted encoded RGB (0.2126, 0.7152, 0.0722).

The model combines additional touches by multiplying the remaining transparency. A pixel is lost at 25% added opacity, or 10% in the stricter test. A case passes if at least 99% of near-white pixels and 95% of streak pixels survive, with a floor of 90% for each near-white region and 75% for each streak.

The wider test crosses eight offsets, four wetness assumptions and four fade settings. It increases model width from 7.5 to 8 mm and peak wet spread from 1 to 1.5 mm. The offsets are four diagonal combinations of ±1 mm per axis and four axial shifts of ±1.5 mm. These are related scenarios on one composition. The taper was explored after the first search. A persistence longer than the look-ahead, different surface or different choice of gaps might change the result.

### Check the arithmetic

Run `python3 v9/anticipation/check.py` from the repository root. The script checks the embedded cases against [the reader table](scenarios.csv), counts the pixels in the animated detail and verifies the [response summaries](response.csv). It uses the Python standard library. The public materials contain rendered images, masks and aggregate results. They support inspection of the comparison, without reconstructing the painting application.

The next test I want to make is a pair of marks on matching paper. Before painting, I’ll circle the streak I want to keep. After drying, I’ll ask someone to trace the movement without seeing my circle. If their finger stops at every opening, I may have saved the white and lost the line.

[The Painter’s Protocol](../../PAINTER.md) · [Back to 24AfterYou](../../README.md)
