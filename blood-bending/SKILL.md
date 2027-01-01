---
name: blood-bending
description: Prepare Claude to work in Blood, the .blood programming language from github.com/anomalyco/blood (native code and WebAssembly). Checks the toolchain, loads the official Blood skill that matches the installed version, decides whether Blood fits the task, then drives the edit, test, check, lint loop. Use when the user says "/blood-bending", "blood bending", "usa blood", "hazlo en blood", "pasa esto a blood", "rewrite this in Blood", or when a task touches .blood files, package.blood or workspace.blood, or needs a small, fast, deterministic WebAssembly core for a web app or game.
---

# /blood-bending

Blood is a young language, so your memory of it is empty or wrong. This skill makes you read the
real thing before you write a line. Order matters: preflight, learn, decide, build, prove.

Checked against Blood 0.0.30 (2027-01-01). Blood is pre-alpha and breaks between releases. When
this file and the installed toolchain disagree, the toolchain wins.

## 1. Preflight

```sh
node <this skill>/scripts/preflight.mjs
```

It finds `blood`, Clang 16+ and `wasm-ld`, then checks and tests a tiny program and builds it to
WebAssembly. It prints one line per step and the path of the official skill. Exit 0 means ready.

If `blood` is missing, show the user what will be installed and follow
[references/install.md](references/install.md). Installing is a change to their machine: do it only
when they asked for it.

## 2. Learn, from the installed version

1. Read the official `SKILL.md` that preflight printed. It ships with the toolchain, so its syntax
   matches. It has a "Write this, not that" table: follow it literally.
2. Do not read whole reference files. Search one section when stuck: `blood guide <topic>`,
   `blood map --sig 'std.f64.*'`, `blood show --docs NAME`.
3. Before writing a helper, run `blood pkg search <word>`. Most small helpers already exist.

Never guess a `std` name. `std.math.sin` does not exist; `std.f64.sin` does. `blood map` tells you.

## 3. Decide if Blood fits

| Good fit | Poor fit |
|---|---|
| Deterministic logic with many tests: game simulation, rules, parsers, schedulers | Page layout, DOM, three.js, WebGL: keep that in JavaScript |
| A hot loop that runs in the browser as WebAssembly | Thin glue around a JavaScript or Python library |
| Small command-line tools | Production systems that cannot absorb breaking changes before 1.0 |
| A new, isolated module with a clear boundary | Code other people must maintain without knowing Blood |

Say the trade-off out loud in one or two sentences when the fit is poor, then do what the user
decides. Pin the version in every project, because there is no backward compatibility before 1.0.

## 4. Build

- New project: `blood new app && cd app`.
- Inner loop: edit, `blood test`. Finish: `blood check` and `blood lint`.
- One error usually causes the next ones. Fix the first, run again.
- Services (`needs { ... }`) replace globals for files, clock and randomness, so tests can swap them.
  Keep core logic free of `needs` whenever you can.
- For a browser module, follow [references/wasm.md](references/wasm.md).

### Porting existing code

1. Keep the old version as the reference. Do not delete it until the new one matches.
2. Draw the boundary first: the pure part moves, the part that talks to the platform stays.
3. Port leaves before callers, and each module's tests with it.
4. Prove equality with a differential test: same seed and same inputs into both, compare the full
   state every step, and report the first step and field that differ.
5. Floating point: `sin`, `atan2` and `hypot` can differ in the last bit between two runtimes, and a
   chaotic simulation amplifies that. Find out where they differ before choosing a tolerance. Never
   widen a tolerance just to turn a check green.

## 5. Prove it

Report what ran, with its output: `blood test` counts, `blood check`, `blood lint`, and the
differential result for a port. `refused` and `executed=0` are not passes. Something that did not
run is reported as not run.

## Windows

Support is experimental. Smart App Control can block unsigned programs that Blood has just built, not
always: it shows up as `failed to start native test runner ... EIO`. Use `blood test --engine vm`: it
interprets the tests and creates no executable. Do not turn off Smart App Control. WebAssembly
builds are not affected. WSL or a Linux machine runs the native tests.

## Hard rules

- Real apps use `crypto.awslc` and `tls.awslc`. The pure Blood crypto is unaudited.
- Use `std.SecureMap` for keys that come from outside; `Map` has no seed.
- Do not run a remote install script without reading it first.
