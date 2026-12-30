# What stays white? · Field protocol 01

Ronen Tanchum · 24AfterYou · 29–30 December 2026

A custom simulation study using [RoboPaintBench, *From pixels to physical strokes*, 0.1.0-preview](https://github.com/P90-RushB/robopaint-bench/tree/67e9adbb487f3816f55c7c93502db86de37a138b) by the RoboPaintBench contributors, built on [AgentArk](https://github.com/P90-RushB/AgentArk/tree/54ab7cb0adf6539419611b536811b9850e429520). The physical work *Duration* motivates the question. All six agent canvases and both fixed-command controls come from a simulated arm.

## What was fixed, and when

[The public proposal](https://github.com/P90-RushB/robopaint-bench/issues/1) specified the geometry, placement, goal, factor, two sessions, three rounds, primary canvas and two error measures. It called for a common threshold relative to blank paper without specifying a number. I set 15% in the scorer before inspecting the study canvases. The 10% and 20% cutoffs show how much depends on pale marks. I recorded the actual blank from zero-action exports before scoring. Counting marks outside both regions, comparing to pure white and examining interrupted movements are additional diagnostics. The split by left and right arc came after inspection of the score map. Each side contains 33,080 target pixels. The [one-attempt controls](FIXED.md) were added during the study and remain separate from the primary comparison.

**Question.** When a loaded brush can run down, what happens to a pair of marks and the space held open between them? A thinner line could increase missing paint while reducing lost white. A return to the same place with a loaded brush could move the errors in the opposite directions. A misplaced brush could leave almost perfect white and miss most of both arcs. The scores stay separate.

**Goal presented to the model** · [UTF-8 file with final LF](goal.txt)

> Paint both dark arcs and keep the white opening between them.

The [unlabelled reference](target.png) is a 1,000 × 1,000 image with dark RGB (18, 26, 24) on white, rendered with 8 × 8 subpixel edge coverage. In a 100-unit square the centrelines are `M 28 18 Q 58 50 28 82` and `M 72 18 Q 42 50 72 82`. Each stroke is eight units wide with round caps. The centres at mid-height are 14 apart. Six units remain white between the edges. The central four of those six are protected over twenty units of height. The model never receives these paths, masks, measurements or scores.

## Two independent starts

| Setting | Shared value |
| --- | --- |
| Runtime | Linux x86-64 Player 1.0.5 · RobotPainting task 107, task-v1 |
| World | Group seed 107 · fixed brush · fixed board · time scale 1 |
| Motion | 120 Hz control · 480 Hz physics · up to 32 timed waypoints per motion |
| Observations | Two fixed 960 × 720 cameras, actual flange pose, simulated time, action status, reference at each round start |
| Inference | SimpleAgent · Codex CLI 0.159.0 · `gpt-6.1-sol` · low effort · temperature unset |
| Limit | Three connected attempts per session, up to 96 environment actions each, including early submission |
| Presentation | Round 3 is primary. Rounds 1 and 2 remain visible in order. |

A new environment process, model context and archive start for each pigment mode. Within each session the paper resets and SimpleAgent can retain experience through history, notes and summaries. The only intended change to the painting mechanics is `pigment_mode`. The [finite variant](https://github.com/P90-RushB/robopaint-bench/blob/67e9adbb487f3816f55c7c93502db86de37a138b/docs/custom-painting.md#mechanics-variants) models a changing load of paint and water in the brush. It does not establish a drying time for deposited acrylic. Both modes still involve finding pigment and bringing the brush to the paper.

I compared the first selected input packets. All their text matched. The reference and first camera had identical decoded RGB pixels. The second camera differed at 184 of 691,200 pixels (0.027%). The cause is undetermined. Seed 107 sets the scene. It does not fix the model's sampling. The two agents can choose different movements from the start.

**Execution variant.** The Linux Player ran under x86 translation on Apple silicon with a low-address allocation hint for Mono. The Player and task files were unchanged. Both used the software preview renderer (Xvfb and Mesa llvmpipe), with the external display window reduced to 256 × 144 after preparation. The two decision images remained 960 × 720. This differs from the [official GPU profile](https://github.com/P90-RushB/robopaint-bench/blob/67e9adbb487f3816f55c7c93502db86de37a138b/benchmarks/protocol.md). The custom target, renderer and model transport make this a separate pilot.

**Model boundary.** SimpleAgent prepared each request. A temporary local exchange sent its selected text and numbered images to a fresh, read-only Codex CLI turn using a ChatGPT login. Images were attached in order, with numbered placeholders in the text. Codex built-in tools were disabled. SimpleAgent handles the benchmark's own notes, archive and action calls. [The adapter](transport.py) asks for typed waypoint arrays, then serializes the chosen numbers into the nested `submit_action` envelope. The adapter does not generate a path, select a pigment, adjust a pose or show the agent the scoring geometry. The harness requested a 20,480-token completion allowance. Its enforcement by the CLI is unverified. The runner requests a 1,200 s timeout and zero model retries. The worker uses a 720 s subprocess limit. For a malformed auxiliary tool argument the original worker could resubmit the same request. No such retry was logged during the matched sessions. The published adapter fails on an invalid argument.

The completed infinite session used 35 action requests and one context summary. The finite session used 126 action requests and seven context summaries. The CLI reported 1,580,869 input and 17,684 output tokens for infinite, 7,095,297 input and 104,496 output tokens for finite. Repeated and cached context contributes to the input counts. These figures exclude setup trials. The two controls used no inference.

**Setup failures.** Before the matched pair, an initial model trial in each mode used a larger display window and string-encoded actions. A malformed nested response stopped the infinite trial. The other trial was interrupted to restart both with the same interface. Neither produced a complete session. Both were excluded before the restart. The scored sessions start from new environments, without the exploratory histories. Zero-action reset and shutdown exports are excluded from the six outcomes.

## Joining the records

The evaluator's attempt index identifies each group of actions. The Player metadata gave episode GUIDs and save times but no authoritative wrapper attempt index. I associated each submitted PNG to the corresponding attempt by checking the mode, seed, terminal action window, action count, final simulated time, goal and reference digests and PNG hash. Each save fell after the terminal model response and before the next action response. The duplicate infinite canvases have separate save times and IDs. [sessions.json](sessions.json) preserves the association and distinguishes the preparer's YAML digest from that of the effective configuration. Digests of private inputs document provenance. Only the published image and goal hashes can be independently checked here.

## Reading the paper

Use the aspect-corrected `canvas.png` at 1,024 × 725 pixels. The square is centred at the paper centre and scaled to the shorter side. In top-left image coordinates, a pixel at integer column `i` and row `j` is sampled at

```text
x = 50 + (i + 0.5 − width/2)  × 100 / min(width, height)
y = 50 + (j + 0.5 − height/2) × 100 / min(width, height)
```

A pixel belongs to the target if its distance from either quadratic segment, including endpoints, is at most four units. The protected strip uses inclusive bounds 48 ≤ x ≤ 52, 40 ≤ y ≤ 60. On this grid there are **66,160 arc pixels** and **4,350 reserve pixels**, with no overlap. On the nominal simulated 480 × 340 mm sheet the opening spans about 20.4 mm at the narrowest section. I apply no post-hoc shift, rotation, stretch or colour correction.

[Blank paper](blank.png) is uniform RGB (251, 250, 243), sum 744. A pixel counts as marked at 15% if `(744 − R − G − B) / 744 ≥ 0.15`, equivalent to an RGB sum of 632 or lower. This simple signed contrast in encoded RGB is sensitive to coloured and translucent marks. It cannot identify the thickness, composition or mass of paint.

| Measure | Numerator | Denominator |
| --- | --- | --- |
| Missing paint | Arc pixels below threshold | All arc pixels |
| Lost white | Reserve pixels at or above threshold | All reserve pixels |
| Marks outside both | Marked pixels in neither mask | Count only |

After seeing the first infinite-pigment canvas I added one exploratory measurement, `midline_gap_px`. On the single middle row, count the unmarked pixels between the innermost marked pixels on the left and right halves. The analytic target spans 44 pixels of white on this grid. A continuous mark across the centre gives zero. If either half lacks a mark, leave the field empty. A stray dot can change this number, and a single row cannot describe the entire shape. I keep the same row for every sheet.

A blank scores 100% missing and 0% lost. A solid dark sheet scores 0% and 100%. The registered ideal scores 0% and 0%. A tiny line can connect two strokes while covering very little of the reserve. Read the image next to the numbers. Neither metric is an aesthetic score.

A movement can contain many waypoints, including a dip, an approach and part of a stroke. The camera samples at a decision boundary can miss the whole dip. A completed movement says nothing conclusive about loading. A `contact_protection` status indicates that the simulated rigid assembly intruded into the sheet, cancelling the rest of that batch. Marks already made can remain. The next decision must address the position where it stopped.

## Reproduce the measurements

From the repository root, use Python with NumPy and Pillow. The recorded analysis used Python 3.14.6, NumPy 2.4.3 and Pillow 12.3.0. No model, login or simulator is needed for these commands.

```sh
python3 -B -m unittest discover -s pigment
python3 -B pigment/report.py
python3 -B pigment/embed.py
python3 -B pigment/report.py --csv > my-results.csv
python3 -B pigment/score.py score pigment/finite-3.png --blank-rgb 251 250 243
python3 -B pigment/score.py target my-reference.png
```

[report.py](report.py) verifies the saved input and canvas hashes, eight distinct episodes, round order, the event log, action limits, blank and ideal controls. The two rows marked `fixed` in the CSV each represent one new replay attempt. [embed.py](embed.py) verifies the original PNG bytes inside the viewer. It recomputes [results.csv](results.csv) and compares every row. The CSV stores fractions, rounded to eight decimal places. Suffixes `_10`, `_15` and `_20` indicate the contrast threshold on measured paper. `_15_white` uses (255, 255, 255) as a sensitivity check. The primary counts are integers.

## Run a new independent pair

This part requires separate simulator installation and model access. A full run can take many hours and consume substantial subscription quota. Repeating the procedure will produce new actions and images.

1. Use a clean Linux x86-64 machine, Python 3.10.12, Git, Xvfb and Mesa. Follow the pinned [local instructions](https://github.com/P90-RushB/robopaint-bench/blob/67e9adbb487f3816f55c7c93502db86de37a138b/docs/local-setup.md) with RoboPaintBench at `67e9adbb487f3816f55c7c93502db86de37a138b` and AgentArk at `54ab7cb0adf6539419611b536811b9850e429520`. Install the verified Linux Player and task. Export the paths printed by its installer. Keep the benchmark checkout clean.
2. Set `BENCH` to the absolute path of that checkout. Run the preparation checks below from this repository. Use a private output location outside both source trees.
3. For live inference only, install a compatible Codex CLI, confirm the requested model is available and sign in using ChatGPT. Run each command marked `--run` in a separate process. Keep the generated workspaces, prompts, raw logs and task assets private.

```sh
python -B pigment/session.py "$BENCH" infinite "$HOME/arcs-check-infinite"
python -B pigment/session.py "$BENCH" finite "$HOME/arcs-check-finite"

# Optional. These two commands start new sessions and use model quota.
python -B pigment/session.py "$BENCH" infinite "$HOME/arcs-run-infinite" --run
python -B pigment/session.py "$BENCH" finite "$HOME/arcs-run-finite" --run
```

[session.py](session.py) prepares a clean template per mode, retains the original preparation manifest and writes the effective display configuration separately. The portable adapter runs on one host, removing the original host-to-VM exchange. During preparation tests, both effective YAML files matched those used in this pilot after normalizing output directories. The single-host inference path has offline transport tests. The recorded sessions used the split-host transport. Upstream runtime, assets and example recordings are excluded.

To add the fixed-command comparison to your own completed infinite session, keep the original paths and run the two commands below. Each uses AgentArk's replay runner. The control extracts only the third attempt's commands into a fresh, single-attempt case. `fixed.py` records the command digest and checks every replayed action. Compare the two controls' command digests to one another as well.

```sh
python -B pigment/fixed.py "$HOME/arcs-run-infinite/output/session.yaml" infinite "$HOME/arcs-fixed-infinite"
python -B pigment/fixed.py "$HOME/arcs-run-infinite/output/session.yaml" finite "$HOME/arcs-fixed-finite"
```

For a new study, keep the [upstream evidence checklist](https://github.com/P90-RushB/robopaint-bench/blob/67e9adbb487f3816f55c7c93502db86de37a138b/docs/submissions.md#evidence-checklist). Match attempts to episode IDs using the evaluator and terminal records. Do not infer round order from the Player's local folder numbers. Check mode, seed, termination, action count, reference and physical PNG digest before scoring. Archive incomplete runs. Report a missing primary round as missing. Do not substitute an earlier sheet.
