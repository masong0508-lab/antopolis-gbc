#!/usr/bin/env python3
"""The live packer must choose baked sky before scanning tile classes."""
from pathlib import Path
s=Path('src/eye_render.c').read_text()
a=s.split('void eye_pack_column(',1)[1].split('void eye_animate_walkers(',1)[0]
assert 'if (r < 3u && !(row[0]' in a, "pure sky still iterates over eight palette classes"
assert a.index('EYE_SKY_TILES[r]') < a.index('for (k = 0; k < 8u; ++k)')
assert 'm |= EYE_PRIORITY[row[k]];' in a, "mixed rows still use a chain of class branches"
assert '*attrs++ = 15u' in a
print("Pure sky uses the direct baked path; mixed rows use an exact priority table")
