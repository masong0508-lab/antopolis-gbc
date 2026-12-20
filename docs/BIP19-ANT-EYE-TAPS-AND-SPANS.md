# BIP 19: ANT.EYE quick taps and surface spans

The D-pad now keeps a direction that was sampled during rendering even
if that tap is released before the end of the two-column update. An
actually held direction wins over a buffered tap. Continuous holds
still use the existing repeat delay and rate; Start retains priority.
A matched playback on the shipped BIP 18 cartridge reproduces a lost
LEFT turn and UP walk, while the new tests demand exactly one turn or
worker move followed by a full view of the new pose.

The **surface** writer loads the colour once and draws up to eight
sequential bytes per group. The separate 96-byte sky clear, ray geometry
and precision, scene selection, number of columns, palettes and
occupancy rules are unchanged. The actual SM83 writer matched the old
span output for every one of 4,753 clipped spans and preserved the
adjacent upper guard bytes. The standalone GB timer probe (16-cycle
bins) measured 1/4-byte spans at the same cost, 16-byte spans at
896→512 guest cycles, 64-byte spans at 2,768→1,088, and 96-byte spans
at 4,016→1,472. This is timed draw work, not whole-game FPS.

The exact playable ROMs ran matching 20-column views in PyBoy. Their
tile maps, palette attributes, bitmap bytes, HUD and ray poses matched.
The sum of guest cycles from each ray entry to its pack entry (ray work
and its following input sample) fell in all three cases:

| Saved ANT.EYE scene | BIP 18 | BIP 19 |
| --- | ---: | ---: |
| Mixed terrain / carrier | 1,029,492 | 999,412 |
| Food detour | 220,480 | 169,680 |
| Cliff-dense home detour | 1,268,252 | 1,250,500 |

The first-to-last ray trace stayed at 29 frames in each fixture. The
first ray to final pack commit elapsed a little less in every case;
no higher whole-view FPS is claimed. Two short D-pad pulse cases passed
on BIP 19, alongside held repeat, chords, exit priority and existing
save/3D transitions. SRAM format, controls layout, and link protocol
did not change; both BIP18/19 mixed host directions passed Orders.
The 64 KiB mapper and 5,999 static RAM bytes are unchanged; 252 fixed
and 60 bank-3 code bytes remain available. No physical cable/FPS claim.

Reproduce matched sweeps with
`python3 tools/gbc_eye_ray_sweep_cycles.py <bip18-rom> <bip19-rom> <output>`
and native span checks with
`python3 tools/gbc_eye_span_native.py <bip18-eye_render.c> src/eye_render.c <lcc> <output>`.
Both scripts use PyBoy; sweeps also need each ROM's symbol/map files.
