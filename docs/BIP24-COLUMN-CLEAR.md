# BIP 24: direct ANT.EYE ray-column clear

Each ray starts with exactly 96 zeroed class bytes. The previous native
routine wrote four groups with a loop counter and saved/restored BC.
This version runs one fixed sequence of 96 stores without touching BC,
DE, or stack scratch. The three existing input samples, ray geometry,
palette/attribute stages and save/link data are unchanged. ROM bank 3
takes the small code-size tradeoff; no extra RAM is allocated.

The same input-driven scene, food and nest sweeps retain all 20 camera
poses and exact tilemap, palette, viewport and HUD bytes. PyBoy measured
1,920 fewer guest cycles in the sum of 20 ray-to-pack intervals in each
scene (96 per ray). The visible sweep frame counts did not change. This
is a bounded renderer speedup, not a higher whole-game FPS claim.
