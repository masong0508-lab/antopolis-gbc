# BIP29: stop repeatedly hiding an already hidden worker
The map now hides only the OAM entries that stopped representing a
worker on this redraw. A fresh world resets the range because title
sprites can occupy gameplay slots. No sprite slots, palettes, animation
cadence or simulation rules were removed. The change adds one WRAM byte
but no new link version or save format.

`tools/gbc_walker_tail_cycles.py` compares real map-loop guest cycles
between two cartridges in PyBoy, using shipping save/continue behavior
and normal battery fixtures. It compares visible OAM and the positions
of all sprites. These are guest loop measurements, not hardware FPS.
