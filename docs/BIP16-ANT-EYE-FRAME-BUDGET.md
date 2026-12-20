# BIP 16: ANT.EYE render budget

- Fill four classified ray pixels each time through the main loop. The
  full 96-pixel clear is now 24 iterations rather than 96; shorter tails
  still use the original byte fill. Ground, sprites, scent and shore effects
  keep the same color and geometry, with no extra buffer.
- Advance the VRAM destination tile as columns are uploaded instead of
  recalculating it for each column. All three existing input reads around
  the ray, palette pack and upload remain in their original positions.
- An experimental title palette optimization saved three PyBoy refreshes
  when continuing but had a failure which was
  repeatable in one version pairing: a BIP15 host missed a movement press
  after leaving Orders when its guest used that candidate. Retaining the
  original post-handshake fill alone was not enough. The experimental
  palette change is not included. Released code keeps the old title,
  boot, link protocol and save setup.

Host checks compare 44,960 exact packed columns and 4,753 bounded spans.
Native comparisons use the same three ANT.EYE fixtures as BIP15 to check
screenshots, viewport tiles, palettes and elapsed refreshes, as well as
linked controls. This is software and emulator evidence, not physical
hardware verification or a whole-game FPS claim.

With PyBoy, the full mixed-terrain sweep dropped from 37 to 32 guest
refreshes; the food (29) and home (38) sweeps were unchanged. All three
completed screenshots match BIP15 byte-for-byte. The exact prior failure
(BIP15 host, BIP16 guest, press after Orders resume) now passes. The linker
leaves the original 142-byte HOME reserve and unchanged WRAM, 266 fixed
bytes and 174 bank-3 bytes free.
