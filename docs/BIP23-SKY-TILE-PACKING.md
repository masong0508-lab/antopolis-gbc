# BIP 23: faster ANT.EYE sky tile packing

The renderer already has exact 16-byte prepared tiles for the top three completely clear sky rows. Copy those bytes directly with a bounded native SM83 routine, rather than updating stack-backed C pointers in the four-iteration copy. Mixed rows still take the original palette and terrain/ant/scent packing path. This does not change classification, palette writes, antennae, view controls, bank transfers, link rules or battery data.

The portable reference comparison checks 44,960 full packed columns. Three paired 20-ray PyBoy sweeps preserved camera poses, tilemap, palette, viewport and HUD. The measured sum of pack-to-commit intervals fell 8.91–15.88% across the tested scene, berry and nest views. First-to-last ray frame counts stayed 29, 19 and 29; this is not a general FPS or physical-hardware result. The exact 64 KiB ROM still uses 5,999 bytes of static RAM, leaves 203 fixed-bank bytes free and increases bank 3 headroom from 74 to 204 bytes.

Run python3 tools/gbc_eye_pack_sweep_cycles.py BASE_ROM CANDIDATE_ROM OUT --expect-faster-packing with PyBoy and the matching map files to reproduce the sweep comparison.

The START+SELECT regression now samples at the ANT.EYE exit fence (the game's button-release wait), not at the end of the host's frame. Faster rendering can leave time for the resumed colony to add 40 scent naturally in that same frame. The test distinguishes that valid autonomous trail from the manual mark of 255 and confirms START still takes priority over a simultaneous mark.
