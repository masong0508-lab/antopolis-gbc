# Antopolis GBC Big Improvement Pass 10: scenario briefs

The title and both Versus transports now show seven numbered scenario cards
with distinct terrain descriptions and early routing advice. The title
makes the two-way Select plus D-pad chord explicit. The new card uses the
existing title scratch past the scenery buffer, no persistent map-name
buffer, and two rectangular tile map uploads instead of separate writes
for every character. Marching ants stay in the bottom scenery row.

No map heights, nest locations, food placements, simulation code, save
layout, or serial handshake bytes changed from BIP 9 (ce6de16). A
full or partial preexisting solo battery save is not replaced by Versus.

## Verification

- The new direct-cartridge smoke test fails BIP 9 on the absent tip and
  position. On this build, PyBoy reads all seven cards in both menus,
  wraps both directions, checks title sprite positions and Start prompts,
  and confirms a failed Link attempt leaves the card and input working.
- `make test`, glyph/layout checks, and art checks pass. Native regression
  gates cover title Help, world load/save/continue, palette fades, queen
  and worker safeguards, ANT EYE input and scene output, local Versus,
  link setup, malformed link values, and BIP 9/BIP 10 mixed pairing in
  both host roles. PyBoy's synchronized serial byte bridge does not
  establish physical timing. Physical GBC and cable play were not tested.
- GBDK cartridge: 65,536 bytes, SHA-256
  `516d76392a7f5c4509a800e19f1a2e0ba798a72fffd872af919474fb73ae3e21`.
  MBC5/battery flags and both checksums pass. Fixed-code space increased
  from 152 to 209 bytes; HOME reserve stayed 142 bytes, switchable ROM
  banks 2 and 3 have 10,971 and 199 bytes free. No bank overflow or
  dropped initializer. GBDK reports existing general build warnings and
  four informational constant-conversion warnings for the tested tile-ID
  arithmetic.
