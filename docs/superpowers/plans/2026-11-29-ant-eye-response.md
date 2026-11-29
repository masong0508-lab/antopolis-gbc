# ANT EYE Response Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Reliable nearby cliff guidance, captured short action presses and less unchanged rendering.

**Architecture:** Prove the bounded detour's actual arrival in ROM3. Fixed-code
sampling collects action edges around existing renderer phases; rectangular
attribute upload and unchanged-worker rejection reduce redundant work.

**Tech Stack:** C/GBDK 4.6.0, native C/Python tests and PyBoy 2.9.0.

**Spec:** `docs/superpowers/specs/2026-11-29-ant-eye-response-design.md`

## Global Constraints

- Preserve assets, controls, world arrays, saves, classic/link simulation and RNG. Keep handshake 5E/A3.
- Retain 64KiB ROM, fixed CODE <=0x8000, HOME reserve >=128 bytes, every bank <=16KiB.
- No framebuffer/world buffer; at most four new transient WRAM bytes. Keep ray/packer bank guards.
- Preserve two-column slices, complete captured-pose sweeps and held-direction repeat phase.
- START takes priority, then A before B. Coalesce rising A/B/START edges within a slice; directions/SELECT use newest held state.
- All displayed text fits the existing 20-column HUD. Work on main; parent owns publishing/package.

## Review Focus

- Actual side-origin diagonal clearance can allow arrival when the cardinal ramp cannot.
- Entry-held START and held A/B must not become false repeated presses.
- Same-worker A during a sweep must not enqueue another sweep or swallow chord actions.
- Food/home state and saved stock/mana/approval must agree after detour arrival.
- The new upload path must preserve both VRAM banks, all viewport bytes and bank/ISR safety.

### Task 1: Deliver verified guidance, input capture and rendering reductions

**Files:** Modify `src/eye_navigation.h`, `src/eye_ui.c`, `src/main.c`, relevant
native fixtures, `tools/gbc_pilot_safety_smoke.py`, `README.md`, and
`MULTIPLAYER_TESTING.md`. Add focused `tools/gbc_eye_response_smoke.py` and wire
it into `.github/workflows/build.yml` if that keeps measurement cases clearer.
Update existing source-extraction checks where the real API boundary changes;
replace brittle source assertions with behavioral checks when practical.

**Interfaces:** Keep `eye_food_bearing` and `eye_ui_guide` output encoding and
signatures. A small helper may prove adjacent-goal detours with the existing
movement rules. Extend the fixed `view_cols` caller interface to carry local
current-key and pending-edge state. Reuse `tbuf[504..515]` for attribute upload.
Use `eye_ui_notice` result 8 for `NO OTHER WORKER`; keep previous result meanings.

- [x] Add baseline-failing food/home detour cases for worker (10,10), berry
  (11,10), h1 world, h3 goal and h2 southern ramp (11,11); expect south.
  Mirror ascent/descent and all orientations, legal diagonal-only arrival,
  both-side tie, neither-side arrival, farther ingress only, alternate berry,
  water and borders. Derive expected movement independently; retain broader
  randomized scan equivalence outside the changed adjacent policy.
- [x] Extend actual-ROM fixtures using original-format battery saves. Prove the
  old wrong direction, then walk the chosen route to pickup and delivery.
  Assert food/carry/occupancy and saved stock/mana/approval 1/12/51 from 0/11/50.
  Use `../gbc-continuation-probes/probe.py` as the recorded baseline source.
- [x] Add actual-ROM workload/input regressions before changing production:
  stationary same-worker A with loaded and empty workers must add zero rays,
  packs, food scans or occupancy updates; A during a turn must add no queued
  sweep. The mixed-terrain RIGHT frames1–2/B frames5–7 fixture must kill the
  adjacent enemy. Add short A and START pulses during rendering, held entry
  START, held button no-repeat, release, switch+move/bite/scent and ordinary
  multi-worker/wet-skip controls. Record intended baseline failures.
  Include SELECT held on entry, press/release HUD transitions across handled
  intervals, idle/no-ray polling, and correct VRAM bank through both transfers.
- [x] Implement the bounded arrival proof without general BFS; preserve all
  unaffected rankings/bands and 20-column labels. Implement the same-worker
  HUD-only notice and keep later chord actions working.
- [x] Add fixed-code joypad sampling at the existing safe phase boundaries and
  rising-edge coalescing for A/B/START. Keep level-sensitive controls current,
  entry suppression, action ordering, two-column scheduling and pose capture.
  Do not remove interrupt guards or change CPU speed.
- [x] Replace viewport scalar attribute writes with one width1/height12
  `set_win_tiles` call per column. Check all 240 attributes and 240 tile patterns
  against baseline for identical views over varied heights, water, carriers,
  scent and antenna/sky. Measure calls and poll/action frame traces; do not
  claim hardware FPS or a universal tap-latency bound.
- [x] Run `make test`, `python3 tools/test_ui_copy.py`,
  `python3 tools/test_art_integrity.py`; build with
  `make GBDK_HOME=../toolchains/gbdk`; verify bank/HOME limits and warning delta
  against `../continuation-baseline/gbc`. Run all six existing actual-ROM suites
  plus new response coverage. Address banking pressure with small refactoring
  within these routines; do not drop features, shorten visual sweeps or widen
  the ROM/save format to make the build fit.
- [ ] Record exact commands/results, hashes, ROM/link-map and memory measures,
  input traces and work counts in the task report and
  `docs/verification/2026-11-29-ant-eye-response.md`. Self-review, check completed
  plan items and commit on local main; parent owns independent review and
  exact-commit hosted CI/ROM delivery.
