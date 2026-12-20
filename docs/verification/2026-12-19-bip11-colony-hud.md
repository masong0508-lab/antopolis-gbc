# Antopolis GBC Big Improvement Pass 11: colony HUD

The strategy status row now restores the held shortcut guide after an
action message expires. Gold denotes the shortcut guide, white denotes
action feedback, and normal counters regain their selective gold labels.
The Solo shortcut guide shows Start for ANT EYE, while Versus shows
Up/Down nest navigation instead, since first-person mode is unavailable
in multiplayer. Gameplay input, message timers, map geometry, saves, and
the wire protocol are unchanged.

The status row caches its visible mode and current hint, so a message
does not write the same 20 glyphs to VRAM again on every HUD update.

## Verification

Native PyBoy keypad test reproduces the wrong palette on BIP 10 and
passes on BIP 11: normal counters, Select guide, fast-forward hint,
restored held guide, selective gold highlights, pause/resume, and the
correct same-GB Versus guide. A separate GBDK in-ROM call hook counts
actual tile-map glyph writes for the same fast-forward hint: **240 → 20**
over its unchanged lifetime, a reduction of 220 writes for that hint.
This is not a whole-game frame-rate claim.

Cartridge SHA-256:
`c846febec5a3d8d20b336362d5258b8fc96a70b827feb449bbbfb02bd18215c8`.
The 65,536-byte MBC5 ROM passes header and global checksums. It uses one
additional byte of persistent WRAM for display state (5,988 static bytes
total), with 173 bytes left in fixed CODE, 142 HOME bytes reserved, and
10,971/199 spare bytes in ROM2/3. No physical GBC/cable testing.

`make test`, UI/art checks, all eleven PyBoy smoke suites and old/new
linked play in both host roles were run on the final cartridge. See
`tools/gbc_colony_hud_smoke.py` for the new verification path.
