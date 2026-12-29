# Two gestures, two beginnings

*Ronen Tanchum · A fixed-command control for [What stays white?](README.md) · 29 December 2026*

The arm reached the end of both movements. In one painting you can follow the brush all the way down the paper. In the other, the only marks are where the brush first touched down.

| Infinite pigment | Finite pigment |
| --- | --- |
| ![Two broad dark arcs facing one another across the sheet.](fixed-infinite.png) | ![Two dark starts fading into the paper near its upper edge.](fixed-finite.png) |

**What can a machine know from reaching a point?** When I draw a line by hand, a thinning edge can change my mind halfway through it. I might go back to the palette. I might let that last trace of colour run out. Here I took the next decision away from the agent. I wanted to see what would survive of a gesture if the only thing I changed was how the brush carried paint.

## The control

I added this test after seeing two rounds from the infinite-pigment agent, before inspecting its third canvas. It is separate from the [proposed two-session pilot](https://github.com/P90-RushB/robopaint-bench/issues/1). The source was the **entire third round of the infinite session**, with its two 16-waypoint movements and one submission. I replayed those commands in order on two fresh simulated sheets, once per pigment mode. No model made decisions during either replay.

| Observable | Infinite | Finite |
| --- | ---: | ---: |
| First motion completed, simulated seconds | 13.1083 | 13.1083 |
| Second motion completed, simulated seconds | 26.2083 | 26.2083 |
| Total marked pixels | 78,866 | 7,706 |
| Marked pixels inside the intended arcs | 13,290 | 0 |
| Marked pixels in the reserve | 0 | 0 |
| Marked pixels outside both | 65,576 | 7,706 |
| Missing paint | 79.91% | 100.00% |
| Lost white | 0.00% | 0.00% |

Look at those last two rows alongside the images. The six-unit opening in the [reference](target.png) is much narrower than the opening on the left. Our registration rule holds the reference square at the short side of the sheet. A person can recognise two arcs while most of the designated area stays bare. On the right, both short marks fall outside that area at the primary threshold. A score of 100% missing paint can coexist with visible paint.

## What did the control hold constant?

I used [RoboPaintBench](https://github.com/P90-RushB/robopaint-bench/tree/67e9adbb487f3816f55c7c93502db86de37a138b) and [AgentArk ReplayAgent](https://github.com/P90-RushB/AgentArk/blob/54ab7cb0adf6539419611b536811b9850e429520/src/agent_ark/ark_eval/run_replay.py). Both fresh sessions ran the Linux 1.0.5 Player, RobotPainting task-v1, group seed 107, fixed brush, fixed board, 480 Hz physics, 120 Hz control and software rendering. Both used the same [goal](goal.txt), image and one-attempt limit. The [mechanics variant](https://github.com/P90-RushB/robopaint-bench/blob/67e9adbb487f3816f55c7c93502db86de37a138b/docs/custom-painting.md#mechanics-variants) was the intended difference.

The original and replayed command strings matched exactly. At both decision boundaries and submission, the reported flange poses, simulated timestamps and action statuses matched across replays at the precision in the feedback. The infinite control reproduced the source PNG byte for byte. We do not have a continuous measurement of individual bristle paths. The finite images alone cannot separate initial load, elapsed time, depletion, contact geometry or the effect of water.

The replay harness reports `match=False` on both compact records. [fixed.py](fixed.py) extracts a single attempt and omits the old rollout rewards and success fields. Those comparison fields therefore fail. The script verifies every ordered action directly. Both replays completed three of three commands and saved their own submissions. This is a custom input control with a separate image comparison.

**Ordered action SHA-256** · `84e10b6073390fd119925fe7f4eed20e361f4fac997b491bb96635c10e2b9f37`. This hashes the compact JSON array of three action strings. The digest records identity. The private source record is required to replay this exact sequence. The script can extract a new control from your own three-round session.

## Check the numbers

Run these commands from the repository root with Python, NumPy and Pillow. They read the saved PNGs locally.

```sh
python3 -B -m unittest pigment.test_score pigment.test_transport
python3 -B pigment/score.py score pigment/fixed-infinite.png --blank-rgb 251 250 243
python3 -B pigment/score.py score pigment/fixed-finite.png --blank-rgb 251 250 243
```

The [scorer](score.py) centres the square on the 1,024 × 725 sheet and tests pixel centres against the original quadratic arcs and the protected strip. Of 66,160 arc pixels, missing paint counts those below threshold. Lost white counts those at or above threshold among 4,350 strip pixels. The [blank](blank.png) has summed RGB 744. A 15% decrease means a sum of 632 or less. At 10%, six pixels of the finite sheet reach the target. At 20%, none do. Neither sheet touches the protected strip at any of the three thresholds.

This pair measures changes in the **image** for one command sequence. There is no measured pressure, pigment mass, wet acrylic or physical plotter in this comparison.

I would give the next agent two questions at the end of a movement. *Where is the brush now? Where did the mark stop?* The distance between those answers is where the next decision begins.
