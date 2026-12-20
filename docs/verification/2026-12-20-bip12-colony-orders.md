# Antopolis GBC Big Improvement Pass 12: Colony Orders

Pause with Start, then press Select to switch between the scrollable
Guide and the new Colony Orders card. Orders names the **map actually
being played**, recommends an opening route, shows the two queens relative
to the local player, and lists live food/mana, hatching requirements and
flood price. These reflect earned perks and the active colony. Solo shows
approval and the next vote in game seconds; Versus correctly omits
elections. The Guide reopens at its previous page and your pending save
or quit confirmation stays visible in either view. D-pad page commands
only scroll the Guide and do not move the paused colony.

The existing 20×18 window clear now writes each row in a single tile-map
upload instead of issuing a call for each cell. It still clears the same
360 tiles and 360 palette attributes. The new card uses the existing
banked text scratch and adds no static WRAM or simulation/save/link fields.

## Evidence

The direct PyBoy keypad route opens The Spiral and checks the actual
queen health, stat rows, unchanged terrain/food/election clock across
360 paused display frames, and exact Guide-page restoration. It exercises
the overwrite and quit confirmations across tabs, continues an
original-format battery fixture with Flood/Egg perks and sees 4 mana/2
food, then plays through a 30-second Same GB handoff and checks both
Black and Red Orders. The BIP 11 cartridge has no Orders tab.
All 30 original Guide positions match BIP 11 tile IDs and palette
attributes, including the final clamped repeat. In the same pause-route
window, instrumented GBDK calls changed from 1,190 individual tile writes
to 219 individual writes plus 38 bulk uploads. This measures graphics
call overhead, not whole-game frame rate.

The mapper-safe bank-2 encoder uses no bank-1 division or multiplication
helpers. All 65,536 vote-clock inputs match the rounded host reference
with overdue values clamped. The final native build uses the same
5,988 bytes of static WRAM. Fixed CODE has 65 bytes spare; the HOME
reserve is 142 bytes, switchable ROM2/ROM3 have 9,977/199 bytes left.
The cartridge is 65,536 bytes with MBC5/battery flags and valid header
and global checksums; SHA-256:
`0a21a82398dd897a2b1318fce88a47e5666efa7e7c6eaf3c034cc90527e0a66d`.

The physical Game Boy Color and cable timing have not been tested.

Full host, glyph/layout and art suites and 12 native PyBoy smoke paths
were run against the final candidate. Shared-byte emulated serial also
passes BIP 12/12 plus both mixed BIP 11/12 host roles, including pausing,
opening Orders where available, displaying each machine's role,
resuming and moving both cursors again. Invalid setup is still rejected.
