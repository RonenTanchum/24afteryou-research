# What stays white?

*Ronen Tanchum · 24AfterYou · 29–30 December 2026 · A custom RoboPaintBench experiment*

I asked a machine to paint two arcs. The part of the drawing I cared most about was the narrow opening between them.

<img src="target.png" width="205" alt="Two dark arcs bow towards each other, almost touching at the centre.">

> Paint both dark arcs and keep the white opening between them.

In the studio, when my hand goes back to a pale stroke, I have to decide how much of the white belongs to the painting. For this experiment I drew a small rectangle in that space and kept it hidden from the model. Then I gave the same model two sessions with a simulated brush. In one, the brush could carry a colour indefinitely. In the other, the load could run down.

## The third sheet

| Infinite pigment | Finite pigment |
| --- | --- |
| [![Two even black arcs across a broad opening.](infinite-3.png)](infinite-3.png) | [![Two arcs made from overlapping dark marks with soft, scalloped edges.](finite-3.png)](finite-3.png) |
| 2 motions · 32 requested waypoints · 26.21 simulated seconds | 13 motions · 156 requested waypoints · 209.39 simulated seconds |

Look at the right edge of the second painting. You can almost count the beginnings of the line.

**Both agents kept all 4,350 protected pixels clear.** I had expected that strip to be difficult to preserve. Instead, the opening at mid-height was 151 pixels across on the left sheet and 129 on the right. The reference called for 44. A machine can keep the middle white by placing the marks too far apart.

[Download the offline viewer](https://github.com/RonenTanchum/24afteryou-research/raw/refs/heads/main/pigment/index.html) and open the saved HTML in a browser. It contains all eight canvases. Switch between **Canvas**, **Guide** and **Score map**. Try the 10% threshold to pick up paler paint. Everything runs locally.

[![Round three score map. Dark green shows overlap with the target. Almost all overlap is on the left arc in both paintings. The protected strip is blue.](score-map.png)](score-map.png)

The map made me look again. Each target arc occupies 33,080 pixels. The infinite brush hit **13,290 on the left and zero on the right**. The finite brush hit **21,703 on the left and 368 on the right**. The right arc is unmistakable in both paintings. Almost all of it lands beyond the boundary I drew.

## What happens if the movement stays the same?

| Same commands · Infinite | Same commands · Finite |
| --- | --- |
| [![Broad black arcs extend across most of the height.](fixed-infinite.png)](fixed-infinite.png) | [![Two brief marks start at the top and fade out.](fixed-finite.png)](fixed-finite.png) |

I took the two movements and the submission from the infinite agent’s third round. I sent that exact sequence through each pigment setting on fresh paper, without another model decision. The reported end poses and times matched. In one setting the brush marked **78,866 pixels**. In the other it marked **7,706**. The infinite replay matched its original PNG byte for byte.

Now compare the two finite paintings on this page. Given its own decisions, the agent built the arcs from repeated short marks. Given the infinite agent’s commands, it left two beginnings. Those are different experiments. The first allows the path and timing to change. The second holds the commands fixed.

[Read the control and verification notes](FIXED.md) · [Inspect the replay code](fixed.py)

## How the forms appeared

| Round | Infinite pigment | Finite pigment |
| --- | --- | --- |
| 1 | [![Two broad arcs, one with a small spur near the top.](infinite-1.png)](infinite-1.png) | [![Broken black contours and a fleck of magenta.](finite-1.png)](finite-1.png) |
| 2 | [![Two full black arcs with smoother upper edges.](infinite-2.png)](infinite-2.png) | [![Soft dark marks overlap to form two facing curves.](finite-2.png)](finite-2.png) |

On the first finite sheet, a short black mark was visible after action 21. A magenta trace appeared at 49. The first separate mark on the right arrived at 83. By action 91 there were five distinct black segments. The agent submitted at 96, the final action available.

On its second sheet the right contour grew from two isolated marks at action 6 to seven at action 9. By 15, both curves looked continuous. On the third, the marks were close together from the first visible pair. These are observations from the two decision cameras. The saved paper carries the accumulated result.

The infinite session repeated exactly the same commands in rounds two and three. The files have distinct episode IDs and identical image hashes. Count that as a repeat inside one history.

## Every round, including the awkward ones

The [original proposal](https://github.com/P90-RushB/robopaint-bench/issues/1) specified round three as the primary comparison. **Missing paint** is the percentage of the target arcs left unmarked. **Lost white** is the percentage of the protected strip covered. Actions include the final submission.

| Mode | Round | Actions | Simulated seconds | Missing paint | Lost white | Midline gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Infinite | 1 | 29 | 85.19 | 78.23% | 0% | 165 px |
| Infinite | 2 | 3 | 26.21 | 79.91% | 0% | 151 px |
| Infinite | **3** | **3** | **26.21** | **79.91%** | **0%** | **151 px** |
| Finite | 1 | 96 | 685.16 | 69.38% | 0% | 134 px |
| Finite | 2 | 16 | 231.94 | 66.31% | 0% | 130 px |
| Finite | **3** | **14** | **209.39** | **66.64%** | **0%** | **129 px** |

The finite agent covered 13.27 percentage points more of the target in round three. Across the 10–20% thresholds, finite missing paint ranged from 64.86% to 68.04% and infinite from 79.89% to 79.95%. All six sheets and both controls kept the strip clear at every threshold. The strip gave us no way to distinguish the conditions in this pilot.

One seed, one model and one connected session per mode cannot establish that a strategy was learned or that finite pigment improves painting. The two agents spent different amounts of simulated time and chose different motions. The fixed-command pair tests one sequence. It does not measure acrylic, force or paint use in my studio.

## What I would ask the machine next

I want to move the task from the middle of the sheet to the edge of a mark. I would give the agent a faint stroke with a narrow reserve beside it, then let it choose whether to return. I would vary the position of the reserve across fresh seeds and record where a brush entered a well, whether its load changed and where the next visible mark began. These are three different events. The simulator feedback I had could not confirm all three.

That is a lesson I can bring back to *Duration*. When I teach a plotter to paint, the end of a movement is easy to specify. The harder question is where the brush stopped leaving a trace, and whether I want it to go back.

## Inspect the evidence

- [Protocol and reproduction instructions](PROTOCOL.md) · [Sampled visits and failure cases](OBSERVATIONS.md)
- [Eight image measurements](results.csv) · [Action status and timing](events.csv) · [Session and canvas digests](sessions.json)
- [Scorer](score.py) · [Offline checks](report.py) · [Fresh session setup](session.py) · [Typed model adapter](transport.py)

```sh
python3 -B -m unittest discover -s pigment
python3 -B pigment/report.py
python3 -B pigment/embed.py
```

Run from the repository root with NumPy and Pillow installed. These checks are offline. The study uses [RoboPaintBench](https://github.com/P90-RushB/robopaint-bench) and [AgentArk](https://github.com/P90-RushB/AgentArk). This is an independent custom task. The studio application, controller, motion files and raw model records stay private.
