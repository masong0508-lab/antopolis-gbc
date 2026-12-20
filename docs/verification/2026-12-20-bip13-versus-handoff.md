# Antopolis GBC Big Improvement Pass 13: Same GB handoff

The pass-and-play card now gives the incoming player a briefing before
Start: which colony is theirs, the live scenario and its route tip, their
queen versus the rival, their mana and food, and the Hold Select + Up
shortcut to their nest. The card remains a hard pause and only Start
hands over control. There is no local election, extra turn tick, or
new save or link state.

The card uses a single 20×12 tile-map upload prepared in switchable ROM
2. It leaves HUD rows 0 and 1 blank during the handoff, so after Start
the game repopulates just those two visible rows immediately. It no
longer clears all 720 tile/attribute entries a second time or shows the
previous player's lingering action hint.

The new test plays both 30-second turns on Pond Hop in a real PyBoy
cartridge. It reads the actual displayed incoming colony and resources,
refuses A while handing over, verifies the world stays frozen while
waiting, and checks the solo battery payload is untouched. A deliberately
retained intermediate ROM exposed the stale outgoing clock as 63 seconds
on the first visible HUD frame. The final test checks the clock before
normal periodic refresh can repair it.

Both handoffs now show 29–30 seconds on the first visible HUD frame
and use 37 rectangular tile-map calls rather than 72 on the matched
BIP 12 route. This measures rendering calls, not physical frame rate.
A separate same-revision GBDK assembly inspection found no cross-bank
math/helper calls in the switchable ROM 2 card encoder.

Shipping candidate SHA-256:
`97d07ff1b15c31656113415dfee5197291ff7586751687c0bfb24f475c666f1b`.
Exact toolchain build held the same 5,988 bytes of static WRAM, regained
68 bytes in fixed code for 133 bytes free, preserved the 142-byte HOME
reserve, and left 9,422/199 bytes free in ROM2/ROM3. The 65,536-byte MBC5
cartridge passes header and global checksums. Physical console or cable
timing were not tested.

Full host/UI/art, 13 PyBoy smoke suites, and paired BIP 13 with matching
and mixed BIP 12 link peers both ways all passed. Both old/new link peers
can still open Orders, display the correct teams, resume, and move.
Malformed lobby input is still rejected. BIP 12 Guide-page glyph and
palette parity and old battery save loading were kept.
