# Which whites belong?

*Duration · Waterfall Pools · Ronen Tanchum*

The brush kept every little opening I asked it to keep. Most of the sky disappeared.

![The simulated ivory marks almost disappear at left. Selective protection restores some at right.](sky.gif)

[Read the new Substack essay](https://ronentanchum.substack.com/p/i-taught-a-machine-to-leave-the-white) · [Download the offline comparison](https://github.com/RonenTanchum/24afteryou-research/raw/refs/heads/main/v9/which-whites/index.html) · [72 results](responses.csv) · [Group evidence](groups.csv) · [Earlier timing study](../anticipation/)

Open the downloaded HTML in a browser. Start with **Shifted**, **30** minutes and **Standard fade**. Change just the pigment to **One fill**. How much light is the result of an empty brush?

## Hold the location still

![Two fixed rings show changes in light at the same two locations under seventeen alternate stroke recipes.](rings.gif)

The percentage under each ring measures the share of one original opening still light at its original coordinates. The ring shows where to look. It is larger than the measured shape. Each frame is a different arrangement, not a moment in a painting. These two details were chosen after analysis to illustrate the contrast.

One source drawing, 27 arrangements per location. Keep the original, use 17 variations for the rule, then check nine others, one per spacing and length pair. The same drawing underlies every comparison. I had seen the collection before choosing the split.

I asked three questions about each opening.

1. Does the source drawing carry light there? Allow a one-pixel axial neighbourhood on the smaller source proof.
2. How much of the opening is still pale on average in the 17 other arrangements?
3. Are there similar paint colours on opposite sides? I looked along eight axes at three distances.

The common light test requires every RGB channel above 227 and a channel span below 20. In the original, keep groups of at least 15 pixels connected through edges or corners, inside the section margins. For similar flanks, both samples must be outside the pale mask and differ by no more than 24 per channel. Sample at 4, 6 and 8 proof pixels.

![The light shapes move into three groups, with teal reserve candidates, ochre uncertain openings and violet likely spaces between strokes.](alphabet.gif)

*One silhouette per opening, scaled to fit. Every classification is provisional.*

| Reading | Rule | Openings | Mean light remaining in nine further arrangements |
|---|---|---:|---:|
| Possible reserve | Source ≥50% and recurrence ≥25%, or source ≥20% and recurrence ≥50% | 25 | 31.4% |
| Uncertain | Neither decisive rule | 264 | 22.4% |
| Likely natural | Source <20%, recurrence <25% and similar flanks ≥25% | 537 | 11.6% |

Each opening gets one vote in the last column. Recurrence measures position. I still need an artist’s judgement about intent. A white shape can move, and ivory can look like bare ground.

## Keep the gesture, change its weight

![A dark field around a violet bloom. The two brushes follow identical paths with different widths.](width.gif)

**Protect all** starts narrowing 2 mm before the width constraint from any light opening. **Selective** keeps hard constraints only for reserve candidates and uncertain spaces. **Feathered** follows the same retained paths as Selective with a softer width request near the remaining gaps. That extra request alone can narrow the local width to 52%, subject to a minimum radius. The hard constraints take priority. I added this treatment after seeing how much texture Selective covered.

![Sideways movement and natural light retention in the shifted contact simulation.](movement.png)

| Treatment | Field travel | Weighted sideways movement | Natural light pixels kept |
|---|---:|---:|---:|
| Protect all | 86.2% | 73.6% | 100% |
| Selective | 94.7% | 89.7% | 36.9% |
| Feathered | 94.7% | 80.3% | 83.3% |

The shifted test assumes 8 mm width, 1 mm displacement along both axes, up to 1.5 mm of spread, 30-minute wetness half-life and estimated pigment fade. No protected pixel reached the threshold for these treatments in that example. Feathering left 14,390 more natural pixels open than Selective. All percentages refer to the full study, not just the pictured details.

- **Movement** sums length × relative width × available pigment × absolute sine of the angle between tangent and original chord. Divide by the uncut reference with standard fade. Only the six curved fields contribute. Travel includes straight fields too. An aesthetic judgement remains open.
- **Light** counts pixels below 25% additional field opacity. The drawings show shape and pigment. The risk calculation separately includes wet spread. Centred uses 7.5 mm width with up to 1 mm spread. Wetness decays from the most recent nearby original visit. Changing the clock in the viewer changes risk with the chosen paths held fixed.
- **Controls** keep timing slots, pigment history and detail marks fixed. Half reach reduces the assumed distance a load carries. One fill limits transfer to the estimated stock. A dry reference removes wet spread. These are simulated brush responses on one drawing.
- **Failure test** moves the wider brush by 1.5 mm in eight extra directions at full pigment. At a 30-minute half-life, 71 of 72 section tests pass for each treatment. At 45 minutes, 66 pass. A pass keeps at least 99% of protected pixels and 90% of each protected opening below threshold. These tests are outside the small interactive table.

Run `python3 check.py` in this folder to verify the published arithmetic and offline table. The viewer reads aggregate results. No studio software, plotter instructions, raw trajectories or private annotation files are included.

[The white between two leaves](https://ronentanchum.substack.com/p/the-white-between-two-leaves) · [After You](https://afteryou.ronentanchum.art/)
