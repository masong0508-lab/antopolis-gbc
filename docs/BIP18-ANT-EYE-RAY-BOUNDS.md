# BIP 18: ANT.EYE ray bounds and sky clear

Each ray already represents map position in 8.8 fixed point. At 32×32,
coordinates are both legal exactly when the OR of their high bytes is
under 32. This replaces four signed bound comparisons without changing
the points visited or accessing any array before the guard. The 96 sky
pixels at the start of each ray now clear in one fixed-size bank-3
routine with eight sequential stores per iteration, preserving BC.
The build rejects geometry sizes inconsistent with these two optimizations.

With the exact previous BIP 17 ROM and PyBoy CGB mode, the difference
between the start of the first and last ray column was:

| Saved scene | BIP 17 guest frames | BIP 18 guest frames |
| --- | ---: | ---: |
| Mixed terrain and carrier | 30 | 29 |
| Food detour | 29 | 29 |
| Cliff-dense home detour | 38 | 29 |

The setup stayed at ten guest frames. Tile indices, palette attributes,
all 3,840 displayed pattern bytes, and HUD text match the previous build
for all three scenes. The 65,536-coordinate and 65,536-axis-pair host
checks preserve the old outside test. Existing response, pilot save and
continuity tests cover independently turning, walking, switching, biting
and saving. Both BIP 17/18 mixed link directions passed Orders. Cartridge
size stays 64 KiB with unchanged MBC/RAM; 266 fixed-code bytes and 53
bank-3 bytes are free, with 5,999 static RAM bytes unchanged.

These are emulator timings of matching saved scenes, not physical
hardware FPS or physical link-cable testing.
