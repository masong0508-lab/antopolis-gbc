# BIP 17: ANT.EYE palette packing

Pure upper sky now writes the baked tile before palette classification: no
eight-pixel material scan, and the copy uses four groups of four bytes instead
of sixteen loop bodies. Mixed tiles use a small class-priority table with the
same enemy/friendly, food, pheromone, water, and land precedence. The live
terrain/scent and art are unchanged, and input polling is not moved.

The mixed-terrain first sweep in PyBoy dropped from 32 to 30 guest refreshes
(37 before BIP16); both other fixtures stayed at 29 and 38. All three complete
screenshots, both texture planes and palettes match the BIP16 fixtures. Delay
before the first ray remains 10 refreshes. Full host checks include 44,960 exact
columns and all 4,753 bounded spans. The shipping ROM passed all 14 ANT.EYE
input/response cases, a save/reopen of The Spiral, and linked Orders in both
mixed BIP16 pairings. Header/bank margins: 142 bytes of HOME reserve, 266 fixed
bytes, 150 ROM3 bytes, unchanged 5,999 bytes static WRAM. No physical hardware
or whole-game FPS claim.
