# Where the brush returns

**If the brush needs fresh paint in the middle of a line, where should it touch down again?**

In *Duration* I’m translating a movement on screen into acrylic on canvas. A return to the palette introduces a pause I never drew. I can ask the brush to go back a little and paint over the end of the last mark. I can also let the pause show.

Here are two small drawings for anyone building a planner, an exporter or a painting robot. Both start with a **synthetic allowance of 50 mm of brush contact**. It’s a number for comparing implementations. How far a real brush carries acrylic is an open studio question.

![Two bends are crossed twice in a 120 mm path. Below, a 40 mm arch reaches the 50 mm limit ten millimetres into a straight continuation.](../images/reload.svg)

[Python example](reload.py) · [Tests](test_reload.py) · [The Painter’s Protocol](../PAINTER.md)

From the repository root, with Python 3.9+ and the standard library, run

~~~sh
python3 -B painter/reload.py
python3 -B -m unittest painter.test_reload
~~~

## I. The corner

[vpype #600](https://github.com/abey79/vpype/issues/600) asks how to overlap a stroke after a dip. This example keeps a hard distance limit and spends part of the **next** load on the overlap. Extending the previous pass by 10 mm instead would require 60 mm from a 50 mm load.

Draw a line through `(0,0) → (45,0) → (45,40) → (80,40)` in millimetres. Both corners fall inside the portions the brush will visit twice. A shortcut between the ends of either overlap would cut across the white.

| Load | Distance along the original line | Repeated | New | Contact |
| --- | --- | ---: | ---: | ---: |
| 1 | 0–50 mm | 0 | 50 | 50 |
| 2 | 40–90 mm | 10 | 40 | 50 |
| 3 | 80–120 mm | 10 | 30 | 40 |
| Total | 120 mm | 20 | 120 | 140 |

The second pass must visit `(40,0) → (45,0) → (45,40) → (50,40)`. The brush arrives at the first bend from the same direction both times.

### Rules for comparing planners

- Start with a loaded brush. Count distance along the artwork while in contact, including repeated portions. Exclude travel and activity at the palette, water and wipe stations.
- Preserve the order and direction of the paths. A lift between two paths can leave paint on the brush. Carry the unused allowance forward, but never draw a bridge between paths or repeat across a lift.
- When the remaining allowance would make the whole first fragment of a new path repeat, reload early. A short path that fits still uses the remainder. Finishing exactly at the limit incurs no final trip.
- Run each colour or fresh brush separately. Record a change in load number as a proposed reload. A change of stroke ID alone means a new path. Empty paths and stationary dots carry no distance in this study.

### Try one vpype layer in memory

The [built-in splitdist](https://github.com/abey79/vpype/blob/c48ec8b985d6b7efc4e5f6457a806c27962bcb33/vpype_cli/operations.py#L865-L901) keeps a single long line intact. On vpype 1.15.0, `splitdist 50mm` kept this 120 mm line in one layer. Here is an opt-in comparison using the same library. Each collection retains the source layer’s name.

~~~python
import vpype as vp
from painter.reload import TURN, split_by_load
mm = vp.convert_length("1mm")
layer = vp.LineCollection([[z * mm for z in TURN]], metadata={"vp_name": "indigo"})
loads = {}
for part in split_by_load((line / mm for line in layer), 50, 10):
    if part.load not in loads:
        loads[part.load] = layer.clone()
    loads[part.load].append([z * mm for z in part.points])
print([round(float(group.length() / mm), 6) for group in loads.values()])
# [50.0, 50.0, 40.0]
~~~

## II. The arch

[DrawingBotV3 #179](https://github.com/SonarSonic/DrawingBotV3/issues/179) asks about periodic tool routines. Before adding a routine, I’d test what its distance counter sees. Try one cubic Bézier followed by a straight line, with coordinates already in millimetres and **zero overlap**.

~~~text
M 0 0 C 0 20 20 20 20 0 L 40 0
~~~

For the arch alone, the chord measures **20 mm**, the curve **40 mm** and the control polygon **60 mm**. If I count the control polygon I would interrupt the arch. If I count the chord I would miss the refill altogether. The first 50 mm ends at **(30, 0)**, ten millimetres into the straight.

For this particular cubic, the speed along the curve is `60(1 − 2t + 2t²)` mm per unit of t. Its integral from 0 to 1 is exactly 40 mm. The Python example samples the arch in 2,048 equal parameter steps. The predicted break is 10.000004 mm into the straight. That numerical error applies only to this example and sampling density.

[DrawingBotV3’s exporter](https://github.com/SonarSonic/DrawingBotV3/blob/2efd85e39fdf39ee35034efa9257b82cccc5e520/src/main/java/drawingbot/files/exporters/GCodeExporter.java#L125-L135) can retain curves. In that branch the [existing distance log](https://github.com/SonarSonic/DrawingBotV3/blob/2efd85e39fdf39ee35034efa9257b82cccc5e520/src/main/java/drawingbot/files/exporters/GCodeBuilder.java#L147-L162) visits both cubic controls and the endpoint. A future refill counter could measure the transformed curve independently. This observation comes from reading the exporter source. The example runs separately.

## III. Would you keep the seam?

For a first physical comparison, use just the first 80 mm of the corner study. Keep the first lift at 50 mm in both versions. In A, return at 50. In B, return at 40. Both require one reload and arrive at the same endpoint. B adds 10 mm of contact and retraces the bend.

Before looking, mark the adjacent white you want to protect. Alternate which version goes first across matched pairs. Record brush, paint, surface, pause, elapsed time and load history on the [session sheet](record.md). After drying, ask a reader who hasn’t seen the order to mark the join, trace any lost white and say which version they would keep, including neither. The additional contact and the extra time in B are part of this comparison. A smoother join might also be the less interesting painting.

**A question for another studio** · [Share a pair](https://github.com/RonenTanchum/24afteryou-research/issues) with your expected cut, actual cut and one break you would protect. Label a simulation and a dry specimen separately. A sketch or a few coordinates are enough.

*Ronen Tanchum · Artwork, studio painting software and research protocol for Duration. Plotter built and engineered by Kobi Markovitch. Supported by Matr Labs, NY.*

[Back to 24AfterYou](../README.md)
