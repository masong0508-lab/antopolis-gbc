# CGB double speed (2026-12-19)

Revision: the commit that adds this file.

- `main()` calls `cpu_fast()` when `_cpu == CGB_TYPE`, after
  `dippinn_logo_play()` and `DISPLAY_OFF`, before tile uploads.
- PyBoy 2.9.0, CGB mode, local GBDK-2020 build: ANT EYE redraw after a turn
  69 -> 39 frames; after a step 62/64 -> 40/34 frames (frames until the
  screen stops changing).
- `make test`, `test_ui_copy.py`, `test_art_integrity.py` and all seven PyBoy
  smoke scripts pass locally.
- `gbc_eye_smoke.py` now samples walker OAM every 7 frames instead of 8.
  With a steady redraw pace, an 8-frame step always landed on the same pose
  (the walkers do animate; the sample aliased).
- Fixed bank: 682 bytes free (728 before); HOME reserve 142 bytes.
- Not measured: real hardware FPS; link play between two consoles.
