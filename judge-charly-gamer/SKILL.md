---
name: judge-charly-gamer
description: Design, critique, prototype, or build video games. Selects a game engine and specialist workflows for the requested game and runs Judge Charly Gamer before construction. Use for game plans, vertical slices, game feel, asset pipelines, 2D animation and visual-art QA, and playtest QA; not for general non-game development.
---

# Judge Charly Gamer

1. Establish **plan**, **review**, or **build** from the user’s words. Default to plan, not build. Extract a one-page brief: player verb, goal/tension/payoff, target platform/devices and input, 2D/3D, team/skills, constraints, one playable slice, explicit non-goals. Detect existing engine/version from manifests and lockfiles; never migrate silently.
2. Run the original, offline route selector: `python3 scripts/studio.py route brief.json`. See [dispatch contract](references/dispatch.md) for input keys and what counts as an available specialist. Select one engine and the minimum support for this phase. Explain the best alternative and why it lost.
3. Produce or read the plan. Run [Judge Charly Gamer](references/judge.md) **before scaffolding, installing dependencies, generating assets, or mutating the project**. Review mode is adversarial and returns a verdict but never builds; plan mode includes the route, slice, and judge. Record evidence and acceptance tests. Re-judge the exact plan after substantive changes, including engine, scope, asset rights or risk changes.
4. Only for explicit build mode, run `python3 scripts/studio.py gate brief.json plan.md judge.json`. A denied gate is not advisory. Resolve the issue or return the exact blocker. A GO is not authorization for additional writes, installs, external services, spending, account actions or publishing. Activation is verified by reading and applying a trusted local specialist's entrypoint and running the selected in-scope workflow, not by listing its name or pasting external prompts. For real dispatch and fallback, follow [dispatch](references/dispatch.md). In absence of the chosen engine, do not describe source drafts as a working game.
5. Build the gated slice only. Test a representative run: first input, first feedback, win/loss, restart, persistence if used, target viewport/input and performance. Report what actually ran, on what environment, and remaining gaps. For an explicit Spine animation, rig, 2D art QA or rendered VFX PNG task, use [T3 Game Art Lab](references/t3-game-art-lab.md) as the optional read-only asset-review specialist. Do not treat a numerical pass as visual approval. Use [source catalog](references/catalog.md) only for the selected workflow's evidence and prerequisites.

Quick start: `$judge-charly-gamer Critica este plan y dime GO, REVISE o STOP. No construyas todavía.`
