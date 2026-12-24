# T3 Game Art Lab | optional asset-review specialist

Upstream: [tuantt-lab/t3-game-art-lab](https://github.com/tuantt-lab/t3-game-art-lab), pinned at [e5024f264049bb57d0dd7100c109a57727a84e5e](https://github.com/tuantt-lab/t3-game-art-lab/commit/e5024f264049bb57d0dd7100c109a57727a84e5e), [MIT license](https://github.com/tuantt-lab/t3-game-art-lab/blob/e5024f264049bb57d0dd7100c109a57727a84e5e/LICENSE). This is a reference integration, not a bundled dependency. No third-party code or sample art is copied.

## Routing

Use when an explicit `spine-animation`, `spine-rig`, `2d-art-qa` or `vfx-png` task is relevant; do not route unrelated games or replace the selected engine. Read the [AI start guide](https://github.com/tuantt-lab/t3-game-art-lab/blob/e5024f264049bb57d0dd7100c109a57727a84e5e/docs/ai-start.md) and one focused skill: [review-loop](https://github.com/tuantt-lab/t3-game-art-lab/blob/e5024f264049bb57d0dd7100c109a57727a84e5e/t3/.agents/skills/t3-review-loop/SKILL.md), [rigging](https://github.com/tuantt-lab/t3-game-art-lab/blob/e5024f264049bb57d0dd7100c109a57727a84e5e/t3/.agents/skills/t3-spine-rigging/SKILL.md), [art direction](https://github.com/tuantt-lab/t3-game-art-lab/blob/e5024f264049bb57d0dd7100c109a57727a84e5e/t3/.agents/skills/t3-art-direction/SKILL.md), [VFX layers](https://github.com/tuantt-lab/t3-game-art-lab/blob/e5024f264049bb57d0dd7100c109a57727a84e5e/t3/.agents/skills/t3-vfx-layers/SKILL.md), or [asset prep](https://github.com/tuantt-lab/t3-game-art-lab/blob/e5024f264049bb57d0dd7100c109a57727a84e5e/t3/.agents/skills/t3-2d-art-prep/SKILL.md). The route may suggest the specialist even if unavailable; only set `available: ["t3-game-art-lab", ...]` after verifying the trusted local revision, Python 3.11+ and tool readiness. Do not execute an arbitrary remote installer or acquire runtime licenses to satisfy a route. No global configuration changes.

## Reproducible check

For a trusted checkout, from its root use `python3 scripts/t3lab.py run` with only the applicable command below. Substitute the user's authorized local files and actual clip, FPS, loop intent and images. Preserve the originals and write a separate revision. Read numeric findings, exit codes and coverage before interpreting them.

| Task | Arguments after `run` |
|---|---|
| Clip and seam | `review-loop/loop check BASELINE.json --clip CLIP --loop` |
| Approved edit boundaries | `review-loop/loop compare BASELINE.json REVISION.json MARKS.json` |
| Rig, exported bones/weights/images | `rig-check/rig REVISION.json --images IMAGES_DIR` |
| Animated effects | `png-check/sequence PNG_DIR --fps FPS --loop` |
| Separated cutouts | `png-check/cutout IMAGES_DIR` |

No looping flag if the clip is not intended to loop. For actual results, save tool output in the project QA evidence. Exit 0 does not prove artistic quality; exit 1 means findings, including potentially deliberate sample faults; exit 2 means unreadable input, not a test pass. The upstream AI start guide lists five smoke fixtures and expected results.

## Judge before handoff

1. Establish an exact approved baseline and marks with frame ranges, parts and intent; do not silently edit unmarked animation or artwork.
2. Check each relevant skin. For constraint effects (IK, transform, path, physics, linked meshes) record unchecked ranges and possible effects on unmarked parts; a dependency warning is not a measured displacement. Treat `NOT CHECKED`, `NOT PLAYED`, `NOT COMPARED`, `MISSED`, `MAYBE` and `ROUNDED` as explicit limitations, not approvals. PNG sequence checks need alpha; absent alpha limits coverage.
3. Re-render or preview at native speed in the intended target using compatible, authorized tools. Upstream supports exported Spine 4.2 JSON, not 4.3/.spine/.skel, PSD or AEP. Preview requires separate Spine runtime license, Chrome/Edge and FFmpeg; upstream preview has only been tested on Windows. Do not install or download these without appropriate permission.
4. Human visual review is required for delivery. The approval JSON binds the handoff to exact file hashes but is not a signature; never synthesize approval. Game feel, readability, style and actual Unity/engine execution are not validated by the numeric checker. Use a representative gameplay check and maintain the existing Judge Charly Gamer gate.

Fallback: when the tool or format is unavailable, give a manual review checklist and identify missing evidence; never claim a T3 execution or successful preview. No generation, publishing, asset redistribution or editor automation is implied.
