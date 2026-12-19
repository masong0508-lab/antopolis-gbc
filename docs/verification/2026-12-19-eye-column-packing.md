# Faster ANT EYE column packing (2026-12-19)

Revision: the commit that adds this file.

- `eye_pack_column` split into three row loops: rows 0-1 (grain only at
  k 0 and 4, precomputed), row 2 (body/limb masks), rows 3-4 (sky formula
  only for row 4, v 0). The antennae step for r >= 9 is kept in each loop.
- `tools/test_eye_column_packing.py`: 44960 identical columns, 4753 span bounds.
- PyBoy 2.9.0, CGB mode: ANT EYE redraw after a turn 31-38 frames (39 before
  this change), after a step 30-31 frames.
- `gbc_eye_response_smoke.py` "double-a": now hooks the final RET of
  `joypad()` and ORs J_A into the six samples of one two-column slice
  (rise, release, rise, held, held, held). It also checks that every injected
  level was consumed. The old fixed frames 3 and 6 fell into two slices once
  slices became ~3 frames.
- Local: `make test`, `test_ui_copy.py`, `test_art_integrity.py`, all seven
  PyBoy smokes, the three EYE_DIAG builds (no bank overflow) and the
  `--case no-ray` response check pass. Fixed bank 682 bytes free, HOME
  reserve unchanged.
- ROM bank 3: 16185 of 16384 bytes used.
- Not measured: real hardware FPS; link play between two consoles.
