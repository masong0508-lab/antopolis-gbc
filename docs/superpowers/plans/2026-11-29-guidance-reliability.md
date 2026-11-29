# Guidance Reliability Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task.

**Goal:** Give reliable local food guidance, decisive adjacent soldier approaches and honest tutorial progress.

**Architecture:** Bounded ingress validation stays with bank-3 guidance; two small fixes reuse existing soldier and tutorial state.

**Tech Stack:** C, GBDK-2020, native C harnesses, PyBoy.

**Spec:** `docs/superpowers/specs/2026-11-29-guidance-reliability-design.md`

## Global Constraints

- Work on latest main and publish normal fast-forward updates; no new PR.
- Preserve content, save bytes, controls and world storage; no new RAM buffers.
- Keep fixed CODE and HOME trampoline ranges legal with at least 128 bytes of reserved HOME growth room.
- Preserve non-target soldier scores and the RNG draw count/order for every legal candidate.
- Shared simulation requires the matching 5E/A3 link handshake after this pass.

## Review Focus

- Isolated cliff berry beside the worker: reachable south fruit wins; isolated-only retains blocked feedback.
- Legal ramp and asymmetric diagonal ingress: valid pickups remain eligible, including map edges.
- Adjacent soldier targets: both teams and defense/siege choose the target even under adversarial rolls.
- Unrelated movement: non-target scoring and RNG cadence remain identical.
- Denied ANT EYE entry: no tutorial event; successful entry records the event and advances only after return.

### Task 1: Deliver verified guidance and colony reliability fixes

**Files:** Modify `src/eye_navigation.h`, `src/main.c`, `tools/test_eye_navigation.c`, `tools/test_colony_defense_source.py`, `tools/gbc_pilot_safety_smoke.py`, `README.md`, `MULTIPLAYER_TESTING.md`; update other narrow tests only where existing expectations enshrine the reproduced fault.

**Interfaces:** Preserve `eye_food_bearing(...)`, `eye_try_step(...)`, `step_ant(Ant *a)` and `eye(void)` contracts. A new internal `eye_food_has_entry(...)` helper may implement the bounded ingress predicate.

- [x] Add a baseline-failing navigation fixture: worker (8,8), height-1 world, berry at isolated height-3 (9,8), reachable berry (8,11); expect south. Cover blocked-only, a height-2 ramp, asymmetric diagonal entry and borders. Independently enumerate actual movement into candidate tiles for randomized equivalence after filtering impossible targets.
- [x] Extend the real `step_ant` harness with scripted rolls: target roll 0 versus away roll 31, both teams, defense and siege. Assert target choice and unchanged RNG consumption, plus non-target/blocked movement behavior. Watch baseline fail.
- [x] Extend PyBoy pilot safety coverage to the tutorial event: denied no-worker entry must leave bit 16 clear; valid entry must set it and permit lesson progression. Run against baseline to prove the defect.
- [x] Implement the bounded navigation predicate, target score 32 after its normal RNG draw, and event relocation. Set the link handshake to 5E/A3. Update player/compatibility documentation.
- [x] Run focused tests, `make test`, UI/art checks, GBDK ROM/link-layout check and the affected actual-ROM smoke tools. Record baseline warnings separately from new warnings.
- [x] Self-review and commit source/tests/docs on local main; root handles independent review, final workflow and normal push.
