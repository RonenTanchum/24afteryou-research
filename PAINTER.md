# The Painter’s Protocol · Two tracings

**Which gaps did I plan to leave, and which did I learn to love?**

[Read the essay](https://ronentanchum.substack.com/p/the-white-between-two-leaves) · [Copy a session sheet](painter/record.md) · [Inspect the brush code](painter/brush.js)

<img src="images/which-mark.png" width="740" alt="Two simulated green strokes curve together. A sliver of white remains at the centre of one drawing. In the other the strokes touch.">

*Two invented gestures. A narrow strip of unpainted paper can change the number of forms we see.*

In the studio I can ask the machine to make a second pass. In front of the painting I can decide that the first pass was enough. I want to catch the instant those judgements diverge.

The first experiment runs on a screen. The second uses human readings of physical specimens. A preference on screen gives us a hypothesis to take to the easel. The two experiments keep separate records.

## I · Teach the system one distinction

[Download the repository](https://github.com/RonenTanchum/24afteryou-research/archive/refs/heads/main.zip), unzip it and open **painter/index.html** with both JavaScript files beside it. Choose A, B or *No preference*. The study runs locally. Save the record at the end if you want to repeat the analysis.

The first three pairs vary one property at a time. The model selects the next five. The ninth pair stays out of training. You see the technical labels after your choice. The model’s last prediction is frozen before you answer, then revealed beside your decision.

| What changes | What the sketch knows | What I look for on a dry sheet |
| --- | --- | --- |
| Spacing | Transverse separation at the two path midpoints | Do the two forms merge? Trace the division. |
| Easing | A local reduction in nominal brush compression | Does the trace thin, break or disappear under the next pass? |
| Load | A dimensionless input to a procedural colour model | Where does pigment become hard to see? Does that place follow the brush? |

### From a line to an envelope

A line has no width. A brush sweeps a region. The [geometry excerpt](painter/brush.js) takes a short line through the middle of the drawing and finds the interval it spends inside each round-ended segment. The app calls this function `capsuleInterval`. In the planner it handles intersections between swept tools. Here I use it as a measuring instrument.

~~~js
const { capsuleInterval } = require('./painter/brush.js');
const crossing = capsuleInterval(
  [-5, 0], [5, 0], { a: [0, -3], b: [0, 3], length: 6 }, 1
);
// [0.4, 0.6] — the middle 2 mm of a 10 mm line
~~~

The interval endpoints are fractions along the first line. The routine clips against the body in the second segment’s local frame and checks its circular caps. A zero-length query or an isolated point of contact contributes no interval. Supply the actual length of the second segment.

In the paired study a 20 mm transect cuts through both leaves. For each segment I use the larger endpoint radius. This gives a conservative estimate of the clear central span for linearly interpolated depths. A closed centre can coexist with a visible white streak. A moving brush can reach a place where it leaves no pigment.

### A useful mistake in the model

This line comes directly from the V8 material simulator. The variable called `pressure` represents nominal displacement in millimetres. We have no force reading.

~~~js
const contactRadius=tapered?radius*(.22+.78*Math.sqrt(Math.max(0,pressure)/7)):radius;
~~~

Put zero into the tapered expression. With a 7.5 mm width setting and the simulator’s 1.07 scale, the model still gives the brush a radius of 0.883 mm. The endpoint can look reassuringly complete in the drawing even if the brush has left the sheet.

The miniature study uses the original radius and bristle expressions. The leaf curves, synthetic load decay, colour treatment and learner were written for this experiment. A single stroke keeps the strongest coverage at each pixel. Dividing the path into more segments cannot repeatedly deposit colour at their joins. A second stroke receives a fresh mask and can deepen the colour.

Try the third pair. The two virtual loads give **exactly the same geometric opening** and visibly different marks. That’s why I record reach and transfer separately.

### What learns

The [learner](painter/preference.js) receives three numbers per drawing. Given coordinates s, r and q, the study uses 7.5 + 1.7s mm of spacing, 1.6 + 1.6r mm of peak easing and a virtual load of 0.58 + 0.40q. These are simulation parameters. The 6 mm physical brush and the simulation width setting describe different things.

For a decisive vote set y to 1 for A and 0 for B. The feature difference d is A minus B. Fit a regularised logistic model with no intercept.

~~~text
p(A) = 1 / (1 + exp(−w · d))
loss = Σ [log(1 + exp(w · d)) − y(w · d)] + ½ ||w||²
~~~

The gradient sums the prediction errors times feature differences and adds w. The code sets the step size using a bound on the curvature of the loss. Swapping the pictures and the answer together preserves the fit. For the next comparison, the model selects the unused pair with the smallest absolute score difference. It can be uncertain about spacing and completely miss a distinction the features fail to express.

~~~js
const P = require('./painter/preference.js');
const history = P.replay([...'ABABABABA']); // invented answers, original order
const last = history.at(-1);
console.log(last.prediction.pick, last.choice); // B A
~~~

Here the model disagrees with the viewer. To replay an exported record, pass `record.answers` and `record.flips` to `P.replay`. Four training pairs reverse at random. The last pair reverses independently. Passes contribute no labels. The model abstains when fewer than three votes count, every vote goes to one side, or the score difference is below 0.15 in magnitude. That cutoff is illustrative.

This small experiment in preference learning uses design variables. The model cannot see a photograph or revise the painting. One held-out comparison demonstrates the method. To evaluate it, hold out whole motifs and sessions, counterbalance sides across readers, compare to a predeclared baseline and count passes separately.

## II · Bring the question back to paint

### 1. Make the first tracing

Choose one boundary and the judgement you might revise. On a transparent sheet mark the area intended to receive pigment **T**, the area to leave open **R**, and undecided areas to exclude. Keep the regions disjoint. Record the narrowest gap, the reason it matters and the smallest visible change you would act on. Freeze this sheet before looking at the dry specimens or the model’s suggestion.

### 2. Make one comparison at a time

Use independently prepared, matched study sheets. Balance which variant appears first and which track it occupies. Repeat across sessions. Define the unit, stopping rule and primary contrast in advance. A hundred pixels from one stroke still describe one stroke.

| Studio question | Hold fixed | Change or control |
| --- | --- | --- |
| Is the pale tail tied to travel? | Support, colour, brush, length and release | Reverse travel and compare earlier and later strokes from matched loads. Score the lift separately. |
| Did blue survive the wash? | Yellow, support and viewing conditions | Compare a return to yellow, yellow after blue and a dedicated brush. Rotate brush identity and note moisture. |
| Can someone locate an accent? | Path, peak and nominal colour | Compare an interior change to the baseline. Include an unchanged duplicate and a second comparison under a crossing stroke. |

Record support and grain, splay, prior colour, load, wash, wipe, elapsed time and wetness. Preserve the decision, plan, actual event and dry result as separate entries. Keep paper and canvas in separate groups. The [V8 comparison](STUDIES.md#the-same-peak) includes unverified profiles that remain simulation studies. This protocol supplies no machine settings.

### 3. Establish the limits of the photograph

Use before, fresh and dry records with scale and consistent light. Keep an unpainted reference and a dry swatch in view. Define “dry” and record the actual interval. Align each specimen to the first tracing. Reserve local landmarks that were excluded from fitting and measure their residuals in millimetres. If they are too sparse to bound error, leave the comparison unresolved.

Use a conservative local bound **u** covering both registrations to intent, including annotation and scale uncertainty. Document its derivation. Withhold the comparison if 2u reaches the narrowest gap or if the references are indistinguishable. Choose a grid fine enough to resolve the boundary. A coarse grid can miss a bridge even at perfect registration.

### 4. Ask the painter before revealing the code

Show one cropped passage without process labels. Ask how many forms the reader sees, which direction the brush travelled, and where it lifted. Permit “unclear.” Then show the whole painting and the paired passage. Include an unchanged duplicate. Ask which version to keep and why. The count of shapes and the preferred painting are separate outcomes.

Make **tracing two** on the dry work. Circle the accidents worth keeping. Place it over the first tracing. Preserve disagreements. Reveal the process labels and any separately recorded model proposal last.

### 5. Score the two kinds of loss separately

For an initially bare area use [example.json](painter/example.json) as a template. The [scorer](painter/score.py) consumes manual annotations on a common square grid. It never reads an image, infers a pigment or connects to a robot.

~~~sh
python3 painter/score.py painter/example.json
~~~

Set `synthetic` to false only for a documented physical pair. Supply a study ID, cell pitch, narrowest gap, local error bound in millimetres and whether both references were usable. Rows run top to bottom, columns left to right. In `intent`, T and R are the two masks and a dot excludes a cell. In `a` and `b`, # means visible paint, a dot means bare and ? means unclear. Use the same visible-pigment criterion throughout.

The scorer drops a boundary band of ceil(u / cell pitch) eight-connected rings, treating the image edge as uncertain. An unclear cell on either sheet excludes it on both. It returns separate matched denominators. A missing denominator yields `null`. Repeat at zero, u and twice u and record any reversal or abstention.

| Synthetic example | Intended colour missed | Reserve painted over |
| --- | ---: | ---: |
| A | 4 of 16 · 25% | 0 of 5 · 0% |
| B | 0 of 16 · 0% | 1 of 5 · 20% |

**B fills the missing marks and also closes the space between the leaves.** This hand-authored example is separate from the browser drawings. One cell can join two shapes. A proportion alone cannot tell you whether they joined. Keep the reader’s tracing beside the counts.

### 6. Leave a record of a change of mind

Copy [the session sheet](painter/record.md) for each pair. Append the first intention, observed result, model proposal, artist’s decision, competing explanation and next test. Keep the rejected example. Retain the original images in the studio. No viewer’s personal record is included here.

## Reproduce the checks

From the repository root with Node.js 18+ and Python 3.9+ installed, no additional packages are required.

~~~sh
node --test painter/study.test.cjs
python3 -B -m unittest discover -s painter
python3 check.py
~~~

The tests cover segment intersections, reversal, the zero-depth assumption, virtual load, adaptive selection, held-out votes, left/right symmetry, missing observations and abstention. The physical hypothesis still needs a matched dry pair.

[Back to the studio](README.md) · [Earlier studies and primary references](STUDIES.md)
