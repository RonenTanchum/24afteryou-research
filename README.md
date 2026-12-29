# 24AfterYou

**I’m teaching a machine to paint. The first lesson is where to lift the brush.**

![A brush loaded with dark green acrylic touches the paper. The mark opens into fine streaks.](images/contact.jpg)

*Studio photograph · 24 December 2026 · Acrylic on paper*

[Read **The white between two leaves** on Substack](https://ronentanchum.substack.com/p/the-white-between-two-leaves) · [Open the illustrated studies](STUDIES.md) · [Check the numbers](#three-small-tables)

In [*After You*](https://afteryou.ronentanchum.art/), moving a finger through a landscape can change where a plant grows. For *Duration*, my robotic painting installation, I stop the growth and take the image apart. Now each mark has to wait its turn for the same brush.

On screen I know where a line ends. On the way up from the surface, a few hairs can still be dragging paint. Give them another millimetre and look what happens to the white.

<img src="images/look.png" width="540" alt="At left a ribbon of white separates two green shapes. At right a green bridge joins them through the middle.">

How many leaves do you see on each side?

I can teach a plotter to go back and fill a gap. **How do I teach it which gaps to keep?**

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

The tables let you check the arithmetic for one simulation. The artwork generator, controller, motion files and studio archive stay private.

## Where would you lift?

<img src="images/four-strokes.png" width="520" alt="Four unlabelled paths. Two shallow arcs above two narrow returning shapes.">

Trace one in the air. Try it backwards. At what point did you feel your hand slowing down?

For the next painting I want to lay two tracings over one another. One records the gaps I meant to leave. The other records the accidents I decided to keep. I wonder where an AI, looking at both, would choose to lift. I imagine a future in which a robot gives both a human gesture and an AI’s proposal a physical life in paint. Today, I make the call in front of the sheet.

**For artists and robotics labs** · [Bring a pair of marks to the discussion](https://github.com/RonenTanchum/24afteryou-research/issues). Show a gap you would keep and one you would repair. What could your instruments tell you about the difference? What did you have to decide by looking?

---

Artwork and research by [Ronen Tanchum](https://github.com/RonenTanchum) · Plotter built and engineered by Kobi Markovitch · Supported by Matr Labs, NY
