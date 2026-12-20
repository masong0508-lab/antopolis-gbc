# BIP 22: skip eight loop branches per ANT.EYE ray

Each ray still starts with exactly 96 class bytes of sky; the clear now
uses four groups of 24 stores instead of twelve groups of eight. No RAM,
ray count, world positions, presentation, input, saves, or link rules
change. The banked routine preserves BC as before. It costs 16 ROM bytes
and leaves 74 bytes spare in ROM3 and 203 in fixed CODE, with 142 bytes
between _HOME and fixed CODE.

Measured with the actual CGB ROM in PyBoy: 20 ray-to-pack intervals are
2,560 guest cycles shorter in all three tested ANT.EYE sweeps, with exact
control pose, viewport, tilemap, palette, and HUD. The final visible frame
numbers do not change because ANT.EYE still commits on its current frame
schedule. This is a modest headroom improvement, not a whole-game or
hardware FPS result. A separate shared cell-offset experiment preserved
pixels but was rejected for costing more cycles.

Run `python3 tools/gbc_eye_ray_sweep_cycles.py --expect-bip22-sky-clear BASE_ROM NEW_ROM OUT`
with PyBoy and the adjacent .noi files to reproduce the matched sweep.
