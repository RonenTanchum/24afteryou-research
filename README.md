# 24AfterYou

**I’m teaching a machine to paint. The first lesson is where to lift the brush.**

![A brush loaded with dark green acrylic touches the paper. The mark opens into fine streaks.](images/contact.jpg)

*Studio photograph · 24 December 2026 · Acrylic on paper*

[Read **The white between two leaves** on Substack](https://ronentanchum.substack.com/p/the-white-between-two-leaves) · [Open the illustrated studies](STUDIES.md) · [The Painter’s Protocol](PAINTER.md) · [Check the numbers](#three-small-tables)

In [*After You*](https://afteryou.ronentanchum.art/), moving a finger through a landscape can change where a plant grows. For *Duration*, my robotic painting installation, I stop the growth and take the image apart. Now each mark has to wait its turn for the same brush.

On screen I know where a line ends. On the way up from the surface, a few hairs can still be dragging paint. Give them another millimetre and look what happens to the white.

<img src="images/which-mark.png" width="720" alt="Two simulated green brush studies, one with a white opening and one joined through the middle.">

*Two marks drawn by the [public brush example](painter/brush.js). How many forms do you see on each side? [Compare the same question as a flat drawing.](images/look.png)*

I can teach a plotter to go back and fill a gap. **How do I teach it which gaps to keep?**

## Which whites belong?

![The pale openings in one drawing rearrange into three groups according to their source and recurrence.](v9/which-whites/alphabet.gif)

I asked the brush to protect every opening. The sky nearly disappeared. [Read the new Substack essay](https://ronentanchum.substack.com/p/i-taught-a-machine-to-leave-the-white) · [Watch the four animations and test the effects of width, pigment and drying](v9/which-whites/).

## Teaching the brush to anticipate a gap

![One light streak keeps 77 or 89 of its 98 pixels depending on when the simulated mark starts to narrow.](v9/anticipation/streak.gif)

My fingers begin to gather before I reach the white. When should the brush begin? [Replay one streak, compare six gestures and try the offline simulator](v9/anticipation/).

## Where the sky turns · V9

![The mountain’s slope carries into the sky through 139 new turning strokes.](v9/turn.gif)

How far into the sky should a brush remember the mountain? In this simulation, 139 new turns reach no new cells in the measured sky window. They change how often the brush comes back.

[Explore nine interactive views and three animations](v9/) · [Watch the repeated visits](v9/visits.gif) · [Compare paint supply](v9/loads.gif)

## What stays white?

| Two movements with infinite pigment | The same movements with finite pigment |
| --- | --- |
| ![Two complete arcs in a simulated painting.](pigment/fixed-infinite.png) | ![Two short black marks fade into the sheet.](pigment/fixed-finite.png) |

Both times the simulated arm reached the end of the movement. Where did the paint stop? When I let the agent choose its own movements, it built both arcs in finite mode from a series of short marks. [See all six paintings and the two controls](pigment/) · [Read the fixed-command experiment](pigment/FIXED.md)

## Between the hairs

![Two simulated dry-brush marks. In one the gaps move. In the other the opacity changes.](dry-brush/brush.gif)

The outline came back exactly as I’d drawn it. Half the white line inside it was gone. In [a dry-brush experiment with Nothing](dry-brush/), I followed a gap all the way to the edge of a mark. The drawing above uses motion and opacity measured in the renderer. [Watch the opening disappear](dry-brush/margin.gif) · [Run the test](dry-brush/#reproduce-it)

How much motion can I keep if that white line has to survive? [A little room to move](dry-brush/TAPER.md) follows eight versions of the same mark across 16 seeds. [Compare the pauses](dry-brush/pauses.gif).

## Where would you lift?

[Download the study](https://github.com/RonenTanchum/24afteryou-research/archive/refs/heads/main.zip), unzip it and open **painter/index.html**. No installation or account needed. Choose between eight pairs of simulated brush marks. A small model learns from your choices and selects the comparisons it finds hardest. On the ninth pair it commits to an answer before you do. You can both decline to choose.

The experiment begins with two pieces of the V8 studio software. One finds where a swept brush enters and leaves a region. The other models the width and broken edge of a mark. Here’s a line I keep coming back to.

~~~js
const contactRadius=tapered?radius*(.22+.78*Math.sqrt(Math.max(0,pressure)/7)):radius;
~~~

Set the nominal displacement called `pressure` to zero. The tapered model still leaves 22% of the radius. Look at the instant the hairs leave the surface. How much of that last millimetre would you trust?

| Inside the study | What you can try |
| --- | --- |
| [Brush geometry and transfer](painter/brush.js) | Change the virtual paint load. The same geometric opening can read differently. |
| [Pairwise preference learning](painter/preference.js) | Replay a sitting, swap sides or inspect why the model passed. |
| [The Painter’s Protocol](PAINTER.md) | Trace intended gaps before painting and valued accidents after drying. |
| [Scoring a physical pair](painter/score.py) | Test the [synthetic example](painter/example.json) where filling the last misses erases a reserve. |
| [Where the brush returns](painter/reload.md) | Follow a corner and an arch to decide where a freshly loaded brush should touch down. |

The preference experiment is new work for this companion. The robot in the studio has no access to these votes. The model sees three design variables. I still have to stand in front of the painting.

## A flower takes time

<img src="images/flower.png" width="476" alt="One plant grows over four colour passes. Cobalt, sky blue, jade and yellow finish at strokes 4,149, 4,433, 4,681 and 5,551.">

*High Mountain Ridges · One simulated plant, 54 paths. Each tick marks one path in the order of the whole painting.*

The first sky-blue petal arrives at stroke 4,369. The first yellow one arrives at 5,519. **The yellow waits for 1,149 other strokes.** If the blue is still wet, those colours may meet quite differently than they would an hour later. We have the order. I still want to see the edge.

## Three decisions at the easel

| Decision | What we tried | What would change my mind |
| --- | --- | --- |
| [Return to a pale area](STUDIES.md#the-pale-tail) | In V7, a photograph helped locate places to revisit in *Waterfall Pools*. | A pale end that stays put when I reverse the stroke would send me back to the paper and the light. |
| [Plan a little overlap](STUDIES.md#one-millimetre) | In V8, we lengthened 778 paths and added 20 ivory marks in a mountain simulation. | Closing a seam can also join two forms I wanted to keep apart. |
| [Ease off inside a stroke](STUDIES.md#the-same-peak) | We varied brush compression along an unchanged path. | I want to know if a viewer can still find the change once a second stroke crosses it. |

<img src="images/gesture.png" width="530" alt="Both simulated sky strokes peak at 5.29 mm of nominal compression. The second eases off by 1.65 mm partway along its path.">

*Two ways of travelling the same line. The curves describe a proposed movement of the brush holder. What survives in dry acrylic is open.*

## Three small tables

Run `python3 check.py` from this directory. It reads three local CSV files with the Python standard library.

- [Flower](data/flower.csv) · Find the intervening strokes between two colours.
- [Reach](data/reach.csv) · Change the assumed width and compare nine placements of the sampling grid.
- [Gesture](data/direction.csv) · Set aside the two colours I only allowed to ease off. See what happens to the story the graph tells.

The tables let you check the arithmetic for one simulation. The complete application, controller, motion files and studio archive stay private.

## Four strokes in the air

<img src="images/four-strokes.png" width="520" alt="Four unlabelled paths. Two shallow arcs above two narrow returning shapes.">

Trace one in the air. Try it backwards. At what point did you feel your hand slowing down?

For the next painting I want to lay two tracings over one another. One records the gaps I meant to leave. The other records the accidents I decided to keep. I wonder where an AI, looking at both, would choose to lift. I imagine a future in which a robot gives both a human gesture and an AI’s proposal a physical life in paint. Today, I make the call in front of the sheet.

**For artists and robotics labs** · [Bring a pair of marks to the discussion](https://github.com/RonenTanchum/24afteryou-research/issues). Show a gap you would keep and one you would repair. What could your instruments tell you about the difference? What did you have to decide by looking?

---

Artwork, studio painting software and research by [Ronen Tanchum](https://github.com/RonenTanchum) · Plotter built and engineered by Kobi Markovitch · Supported by Matr Labs, NY
