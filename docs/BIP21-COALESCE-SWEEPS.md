# BIP 21: no extra ANT.EYE sweep for a pose already queued

When the last two columns of a sweep finished and another turn landed in
that input slice, the new pose could mark a sweep dirty before column zero
had even captured its pose. After the correct view appeared, the engine
rendered the same 20-column picture again. An unstarted sweep now uses the
latest pose without setting a new redraw request. Mid-sweep input still
queues a complete next picture and never mixes camera poses in one sweep.

Actual PyBoy regression: a controller tap initiates angle 1; two pulses
sampled in its sweep (including columns 18–19) move to final angle 3.

| Exact boundary replay | BIP 20 | BIP 21 |
|---|---:|---:|
| Rendered poses | 1, 3, 3 | 1, 3 |
| Ray / pack operations | 60 / 60 | 40 / 40 |
| First-to-last ray frame span | 89 | 59 |

The final viewport patterns and attributes match byte-for-byte; the span
includes removal of the redundant pass, not a claim that the initial view
appears 30 frames earlier. BIP 20 and BIP 21 produce exactly the same ray
poses, viewport, HUD and cycle counts in three unaffected fixed sweeps
(mixed terrain, food detour and cliff-dense home detour). A different
ray-lookup optimization was tested and rejected because it used more cycles.

The full 21-case gameplay response suite, 13 pilot/safety cases, authored
map boot and save, invalid-save guards, both mixed BIP20/21 versus link
host roles, and real carrier-save cold loading through BIP20→21→20 all
pass in PyBoy. The 64 KiB mapper, battery format, handshake, static RAM
(5,999 bytes), and bank-3 headroom (90 bytes) stay unchanged. Fixed space
free is 203 bytes. No physical cartridge or cable was tested.

The focused boundary regression is:

    python3 tools/gbc_eye_response_smoke.py build/empire-ants.gbc --case sweep-boundary --out build/sweep-test
