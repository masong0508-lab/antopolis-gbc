# Antopolis GBC Big Improvement Pass 9: Versus setup

When starting a two-player game, you can see the map, terrain brief and
difficulty before pressing Start. Tap Select to cycle among Random and all
six authored maps, or hold Select and use Left/Right to go backward or
forward. Plain Left/Right still picks Same GB or Link Cable. Returning to
the title keeps the last map you chose. Linked play uses the map, difficulty
and random seed of the player who presses Start.

The guest stages the four original setup bytes locally and accepts them
only after all four arrive and the difficulty/map indices are valid. An
incomplete or invalid packet no longer overwrites the guest's selections.
On a timed-out byte, remaining bytes are skipped rather than each taking
another timeout. No change to matching-ROM greeting 5F/A4, serialized
settings, map IDs, match simulation, or battery-save format.

Verification: GBDK native cartridge and PyBoy 2.9.0. Full host tests plus
UI/art checks, all eight existing emulator smoke suites, and new local
Versus and linked-cart tests. The local test drives keypad menus, checks
no-cable retry and return-to-title behavior, compares all 1,024 live Spiral
height bytes plus both nests, and proves Versus cannot overwrite a solo save.
Two concurrently emulated cartridges negotiate host Spiral and Hard,
move independent player cursors, and keep guest settings when the link
delivers an invalid map byte. Matching BIP8/BIP9 combinations passed with
either ROM hosting. No physical serial timing or hardware FPS measured:
PyBoy's shared-byte transport synchronizes the emulated transfers.

Regression controls: BIP8 fails the lobby map visibility test and accepts
the invalid map instead of rejecting the setup. The older title smoke
assertions were aligned to BIP8's actual map shortcut (the title row no
longer contains the former goal text); pause/help checks remain intact.

ROM size 65,536 bytes; SHA-256:
cb84aa3df5476272220c17c93dbe9b06efd0b99e99bcb964b5b01cc0393192fc.
Header and global checksums passed. GBDK trampoline reservation is 142
bytes; fixed code has 152 bytes left and ROM2/3 have 11,557/199 bytes left.
