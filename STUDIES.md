# Where the brush leaves the surface

[24AfterYou](README.md) · [Studio essay](https://ronentanchum.substack.com/p/the-white-between-two-leaves) · [Data](data) · [Arithmetic check](check.py)

![A brush carriage above a painted sheet, with a row of paint cups beyond the rail.](images/whitewater.jpg)

*Whitewater Bloom Gorge · Acrylic on paper · An earlier studio view*

The installation is conceived for canvas. My calibration observations here come from paper. I keep three things separate when I look at a stroke. What did I ask the holder to do? Where might the hairs have gone? Where can I still see colour?

<img src="images/bristles.png" width="510" alt="A brush touches down, bends behind the moving holder and straightens as it lifts.">

*An illustration of a possible movement. See [Gülzow and Deussen, figure 7](https://www.mdpi.com/2076-0752/11/4/77) on how a brush can carry a mark past the end of its path.*

## Two yellows

I start with 24 colours in code and twelve cups for acrylic. A 6 mm brush on the left mount returns to a cup for more of the same colour. A change of colour takes it through water and across a sponge.

<img src="images/stations.png" width="494" alt="Twelve palette cups with a short route back to the same colour and a second route through wash and wipe.">

*The two journeys, rearranged for clarity. The mountain plan calls for 482 pickups, ten washes and ten wipes.*

I want to put two yellows beside each other. One follows yellow. One follows blue. I’d add a third, using a dedicated brush, and rotate which brush plays each part across sessions. I’d record moisture, hue, width and streaking separately. A thinner layer of yellow could look different even if no blue survived the wash. [Chen and colleagues, section III.C](https://arxiv.org/pdf/2403.12214#page=4) describe a mural system that assigns separate brushes to colours.

## The pale tail

**Studio observation.** On 25 December the last part of a 40 mm ivory pull looked dry to me. I asked for one millimetre more descent and preferred the second mark, 15 mm away. We changed tracks and made the marks in sequence. The amount of paint in the hairs was unknown.

**Photographic evidence.** In a different study, *Waterfall Pools*, V7 used a photograph to select pale places and the original drawing to propose 212 sky paths and 90 landscape paths. Four corners and 35 local matches helped align the photograph. Coloured landmarks were scarce in the sky. I approved the first return. The final dry appearance remains unverified.

<img src="images/fifths.png" width="472" alt="Pale samples rise from 33.0% to 50.6% along the stroke. Across a brushful they peak in the middle. Across the sheet the range is 11.5% to 73.7%.">

*Sky only. Each bar gives the share of samples that looked pale under a colour threshold in one photograph. The bottom strip groups them by location across the sheet.*

The image analysis used the warmth of the ivory as a proxy. Pale acrylic and bare paper can be hard to distinguish. Neighbouring samples overlap. The separate summaries cannot tell us how far a particular brushful had travelled at a particular pale spot.

**A test I’d trust.** Reverse the direction of matched pulls and balance track and order. Compare early and late pulls from independently documented loads. Photograph reference patches of clean paper and dried ivory under fixed light. Keep entry and lift separate from the stroke body. Exclude a gap from judgement if the local alignment error could span it. A travelling pale end could implicate the brush or the lift. A fixed one would draw attention to the surface, lighting or alignment. Repeat across sessions and keep unresolved cases in the record.

## One millimetre

**One simulation.** The following studies use *High Mountain Ridges*, seed 3724066931, V8 at 0.95× spacing, with a 70 mm planning cap and 5,956 paths. The plant in the [opening study](README.md#a-flower-takes-time) is one of the forms in that plan. [Its table](data/flower.csv) uses one-based positions in the full sequence. Subtract one from the difference between the first yellow and first sky-blue petals to count the other strokes between them.

I drew each path as a band of constant width with round ends. A point counts once per path, even when a path curls back across itself. The inner rectangle measures 676 × 966 mm. At half-millimetre intervals it contains 2,612,064 sampling points.

<img src="images/width.png" width="498" alt="The fraction out of reach drops from 6.78% to 2.00% as assumed width changes from 5 to 6 mm.">

*Same paths, different imagined widths. The line connects results for a centred grid.*

At 6 mm, shifting the sample grid gives a range of 2.0009% to 2.0150% unreached. Narrow the band by one millimetre and the centred result jumps to 6.78%. Here that single change in width matters more than any of the nine shifts. A dry brush can move across a point without leaving visible colour.

<img src="images/overlap-and-time.png" width="530" alt="Two simulated mountain maps separate same-colour and cross-colour visits, then show how far apart the first and last visits are in stroke order.">

*Left, which colours meet. Right, how long the first stroke waits, counted in positions in the plan. Both use the centred 6 mm band.*

Of 1,381,554 revisited points, 188,809 have a first-to-last span greater than 1,000 positions. Of those, 170,342 see multiple colours. It would be interesting to photograph one such crossing just before the final visit and again after drying. No clock time or mixing can be inferred from the span.

**Reading [reach.csv](data/reach.csv).** Each width has nine grids with offsets of −0.125, 0 or +0.125 mm on each axis. Each row partitions the interior into unreached, single, repeats of one colour only, several colours each occurring once, and several colours with a repeat. The final two columns count nested subsets of revisited points. The nine grids test sensitivity to alignment. They come from the same simulation.

**A competing approach.** V8 also anticipated seams by extending 778 strokes and inserting 20 ivory marks. To separate the effects I would compare the original, extensions alone, insertions alone and both on the same scene. Before seeing the results I would mark the gaps I wanted to preserve. The V7 photograph is from another painting and cannot serve as the control.

## The same peak

I took one sky path and kept the peak at 5.29 mm in two simulations. The second version eases off by 1.65 mm at one point. A reader could try to locate that change in a pair of dried marks, with an unchanged duplicate as a control and a chance to answer “I can’t see it.” I’d repeat the comparison under a crossing stroke.

<img src="images/compression.png" width="520" alt="Simulations of nominal compression for the original and expressive plans. The common scale runs from 0 to 10 mm with a line at 7 mm.">

*These maps use a different model. The footprint varies with nominal compression and uses a 7.5 mm width setting. A crossing shows the last stroke, so it can hide an earlier gesture.*

**Physical limit of the evidence.** Compression here means proposed displacement from a first-contact reference. We have no measured force. A stationary test at one location on paper reached 7 mm. In the expressive simulation 194 strokes exceed that reference, reaching 9.82 mm. Those cases are unverified. The maps are for comparison only.

<img src="images/mix.png" width="510" alt="Only relief occurs among the 1,391 changed strokes in Deep ink and Plum violet. For the other colours, 291 of 339 changed paths vary in both directions.">

*I put a rule into the painting and almost mistook it for a discovery about expression.*

Across all colours, 1,397 of 1,730 changed strokes only ease off. But I only allowed Deep ink and Plum violet to ease off. Set their rows aside and 291 of the other 339 changed strokes go both ways. The composition of the picture, lengths of paths and eligibility for changes vary with colour. This comparison describes my choices in one plan.

**Reading [direction.csv](data/direction.csv).** One row per colour. Compare the proposed displacement with the original along each stroke. Ignore absolute differences at or below 0.00001 mm to suppress numerical noise. A negative difference means less compression, a positive one means more. A stroke can have neither sign, one sign or both. P05 and P20 are the two constrained colours. The cutoff has no claim to perceptual significance.

## What can be repeated?

Run `python3 check.py` with the three public CSV files. The check recomputes the counts and percentages from these summaries. It cannot regenerate the trajectories or validate a wet painting. For a future trial I’d record each planned reserve before painting, each accident I decided to keep afterwards, and the marks on which my judgement changed. In [FRIDA](https://arxiv.org/abs/2210.00664), the robot can look again as it works. In these studies I was the one looking again.
