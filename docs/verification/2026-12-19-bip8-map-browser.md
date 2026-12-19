# Antopolis GBC BIP #8: map browser

Base: 6dde922e40747a1b9d6ff1bd38ad0b5fe6c1c161 (BIP #7).

- Tap SELECT to advance, or hold SELECT and tap D-pad Left or Right to
  browse back or forward without changing the difficulty setting. A
  release after a direction chord does not step again. No new map IDs.
- Each map has a short terrain brief on the title, below its name.
  The six existing authored maps and RANDOM's generation stay intact.
- START, SELECT+START sandbox, the tutorial, and battery Continue use
  their original meanings. Save representation and link greeting/map byte
  are unchanged. No multiplayer sync algorithm changed.
- The added keypad regression fails on BIP #7 (Left on RANDOM results
  in THE MOAT, not POND HOP) and checks both wrap directions and brief text.

Build: `make GBDK_HOME=<GBDK>`; verify with `make test`, PyBoy's
`tools/gbc_hand_map_smoke.py build/empire-ants.gbc`, and bank-layout
checks from `.github/workflows/build.yml`. Physical cartridges and the
two-device link were not tested.

Verified native GBC cartridge with PyBoy 2.9.0: both map wraps, unchanged
difficulty, title briefs, actual Spiral heights/nests/berries, save magic,
restore of all 1,024 saved height values plus both nests, and retaining
the shown map when starting sandbox. Full host suite, UI, and art passed.
Bank limits: 142 bytes trampoline reserve, 194 fixed-code bytes free,
ROM2/3 margins 11,557/199 bytes; header and global checksums passed.
