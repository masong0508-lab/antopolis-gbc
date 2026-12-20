# Antopolis GBC BIP 14: faster ANT EYE entry

The **Select + Start** transition builds the whole static window map in
existing scratch memory and uploads it as one rectangle. Two smaller
rectangles restore the border's gold/white palettes. The scratch is then
reused for the antenna masks; there are no new permanent buffers. This
does not change ray marching, live food, movement, saves, or link rules.

The old setup drew 240 tile indices, cleared 120 border cells, wrote
71 static glyphs, and set 120 borders one cell at a time. The replay
counts 595 cell calls including the first live text; the new build makes
44 live text calls and three bulk uploads before the first ray. The
first ray arrives one PyBoy guest frame earlier in all three routes.
This is a transition improvement, not a whole-game FPS claim.

| Original battery fixture | Frames from entry marker to first ray (old → new) | First ray to last ray (old → new) |
| --- | ---: | ---: |
| Mixed world, rival worker and food ahead | 11 → 10 | 38 → 37 |
| Steep berry cliff and alternate approach | 11 → 10 | 29 → 29 |
| Carrying food around a cliff to the nest | 11 → 10 | 38 → 38 |

The three matched first complete screenshots are byte-identical, as
are all six header/footer rows, their CGB palettes, and the final 240
displayed ray attributes and pixel patterns. Bank 0 retains 142 bytes
before fixed CODE; fixed CODE has 280 free bytes (133 before). Bank 2
has 9,073 free; ROM3 stays at 199 free. Static WRAM is unchanged.

Run the CI entry check using PyBoy 2.9.0 against a built cartridge:

```sh
for fixture in scene food home; do
  python3 tools/gbc_eye_entry_smoke.py build/empire-ants.gbc \
    --fixture "$fixture" --out "build/eye-entry/$fixture" || exit $?
done
```

To compare exactly against BIP 13, run the same script against its
ROM and matching .map/.noi files with `--record-untuned`, then supply
the corresponding `entry.json` as `--baseline`. No physical Game Boy
Color display timing was measured.
