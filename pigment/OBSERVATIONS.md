# What the two cameras could establish

I reviewed paired overhead and oblique images at decision boundaries. The action numbers below refer to [the event log](events.csv). The readings are descriptive and unblinded. A view can show the tip above a well, a mark remaining after a lift or the arm obscuring the sheet. A single command can move between the palette and paper several times between two such views.

## Returns to the palette

I grouped consecutive observations near the palette and separated them when the tip returned to the paper side. An approach includes a raised brush. I kept ambiguous evidence in the notes. The groups are **sampled positions**, with no estimate of successful pickups.

| Session and round | Palette-side observations after action | What remains uncertain |
| --- | --- | --- |
| Infinite 1 | 2–6, 11, 16, 18–21, 24–25 | At 16 the brush is raised. At 19 it is between wells. At 24–25 it is near black and partly hidden. Action 24 reports that the motion did not reach its target. |
| Finite 1 | 1–3, 10, 16–20, 46–47, 52, 58–59, 80–81 | The tip looks dark around 17–19. At 80 the overhead view projects it onto a pale blue well, while the oblique view shows a raised brush. |
| Finite 2 | 1 | A raised dark tip, with no lasting mark yet visible on paper. |
| Infinite 2–3, finite 3 | No clear palette-side return in the sampled endpoints | A whole visit can fall inside one batch. |

**Water visits and successful pigment pickups remain unresolved in all rounds.** No sampled pair confirmed entry into water. Dark bristles, a palette-side position and `motion_complete` are insufficient evidence of transfer. Task-v1's records in these runs supplied no distinct successful-pickup event. Any protocol that needs counts should log well identity, entry and exit time, and load before and after the visit.

## Marks that survived the lift

- **Infinite 1** · Brush-shaped dark regions at 8–9 and 12–14 disappeared after the brush moved. Paper still appeared blank at 25. The first clear persistent black mark was visible at 26, the left arc at 27 and both arcs at 28.
- **Infinite 2–3** · In each round the left arc appeared after the first movement and both after the second.
- **Finite 1** · At 7–9 the bristles appeared to splay without leaving a persistent mark. A black dash was visible at 21 and a magenta cap at 49. The right dash appeared at 83. Further segments appeared at 88, 89 and 91. A gap remained in the lower left at 95, with a fading dotted tail below the right.
- **Finite 2** · A left mark appeared at 2. Upper-right marks were visible at 6. Gaps on the left narrowed at 10–11 and on the right at 12–14. By 15 the two curves looked continuous.
- **Finite 3** · Two adjacent dark marks were visible at 1. The left contour extended through 7. A right mark appeared at 7 and the right contour grew through 13.

These are first-visible samples. Neither a time of first contact nor the number of separate physical strokes can be reconstructed from them.

## Motion failures

| First round | Motion complete | Contact protection | Motion not reached | Batch duration exceeded | Unreachable waypoint | Submitted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Infinite | 24 | 3 | 1 | 0 | 0 | 1 |
| Finite | 63 | 19 | 10 | 2 | 1 | 1 |

In the next two rounds of both sessions, all motion commands returned `motion_complete`. All six rounds ended by explicit submission, including the finite first round at its action limit. Both controls completed both movements. The task's submission signal tells us a canvas was saved. The image measurements answer a different question.

The simulator reports contact protection when the rigid part of the brush assembly intrudes into the paper. This stops the rest of a batch. A gap after a stopped movement has several possible causes. An image alone cannot tell us whether the brush was unloaded, out of contact or interrupted.
