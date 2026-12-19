# Title MAP choice with six hand-made maps (2026-12-19)

Revision: the commit that adds this file.

- Maps come from the GBA port (antopolis-gba `src/maps.h`, round 7), packed
  2 bits per square with berry and nest lists in ROM bank 2
  (`_CODE_2` 2263 -> 4507 bytes).
- Title: SELECT release cycles `mapsel` 0..6 and redraws row 14.
  `gmap` is the map in play (0 for tutorials). `hand_map_load()` runs with
  interrupts off, like the bank-3 terrain helpers.
- Save byte 0: 0xA7 random map, 0xB1..0xB6 hand map. Nests are restored
  from the map on continue. Link greeting 0x5E/0xA3 -> 0x5F/0xA4 and the
  host sends `mapsel` after the level.
- PyBoy 2.9.0, CGB mode: `gbc_hand_map_smoke.py` passed (title list,
  THE SPIRAL heights/nests/berries live, save byte 0xB5, continue restores
  the centre red nest, SELECT+START sandbox on THE MOAT keeps THE MOAT).
- Local: `make test`, `test_ui_copy.py`, `test_art_integrity.py`, the
  bank-layout check (407 bytes free) and all eight PyBoy smokes pass.
- Not tested: two linked GBCs; real hardware.
