# BIP 20: ANT.EYE quick scent, steadier steering and faster columns

- A brief SELECT press now marks the selected worker's actual cell even
  when it is released in the middle of the ray slice. The status reads
  **SCENT MARKED** for that action; it does not leave the controls row
  showing SCENT ON. Holding SELECT continues to mark the normal trail.
  START still exits before pending scent, and a simultaneous failed
  bite or worker change keeps its own message.
- A momentary opposite direction no longer resets the repeat phase of a
  direction that remains held. Existing holds, tap-to-turn, tap-to-walk,
  chords and action precedence are preserved. Two native negative
  controls reproduced the bugs on the exact BIP 19 ROM.
- The SM83 palette selector reads up to eight classes through one
  advancing row pointer. It retains entity > scent > water > terrain
  and bails out at the first entity. Sky baking, PPUs, graphics and
  every map and input rule unrelated to the fixes are unchanged.
  17,648 actual native palette rows matched the old result.

Three matched actual-ROM PyBoy runs had identical 20-ray poses, HUD,
tile maps, palette attributes and all viewport pattern bytes. Measured
guest-clock intervals from entering each ray through its pack commit:

| Saved scene | BIP 19 total cycles | BIP 20 total cycles | First-to-last-ray frames |
| --- | ---: | ---: | ---: |
| Mixed terrain and carrier | 3,018,340 | 2,575,220 | 29 → 29 |
| Food detour | 2,553,524 | 1,986,992 | 29 → 19 |
| Cliff-dense home detour | 3,253,968 | 2,836,200 | 29 → 29 |

The control-only build was also measured as an A/B comparator. In all
three cases, adding only the palette scanner reduced work between ray
entry and pack commit, and saved ten frames in the same food detour.
Long waits and cadence quantization explain why the other two scenes
still span 29 frames; this is not a whole-game FPS or hardware claim.

Full host and art/UI suites, all 20 native gameplay/response cases,
13 native pilot/save cases, repeat 2D/3D, authored maps, Versus map
selection, and both BIP19/20 mixed link host roles passed. The
64 KiB mapper, SRAM format and static 5,999 RAM bytes remain unchanged.
The fixed bank leaves 230 bytes free and bank 3 leaves 90 bytes free.

Reproduce the native scanner with
`python3 tools/gbc_eye_palette_native.py src/eye_render.c <lcc> <out>`
and paired sweep timing with
`python3 tools/gbc_eye_ray_sweep_cycles.py <old-rom> <new-rom> <out>`.
These are emulator checks, not physical link-cable coverage.
