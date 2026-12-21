# BIP 28: validate the flood footprint
A flood that cannot lower any land now gives NO LAND TO FLOOD rather
than draining mana, claiming success, advancing the lesson event or
painting unchanged terrain. A valid flood still lowers its clipped
3×3 area one level, protects nest cells, and removes any submerged
berries. Natural earthquakes retain their previous draw and RNG order.
Versus cable play requires matching BIP28 cartridges; saves are unchanged.

`tools/gbc_flood_smoke.py` boots the normal cartridge in PyBoy, loads a
checksum-valid battery save, and taps SELECT. It checks a real edge
flood (both submerged berries and a hill that stays dry) and a water-only
attempt with enough mana. No writes to live game state are required.
