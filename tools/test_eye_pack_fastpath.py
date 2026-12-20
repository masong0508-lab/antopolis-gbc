#!/usr/bin/env python3
"""The live packer must choose baked sky before scanning tile classes."""
from pathlib import Path
s=Path('src/eye_render.c').read_text()
a=s.split('void eye_pack_column(',1)[1].split('void eye_animate_walkers(',1)[0]
assert 'if (r < 3u && !(row[0]' in a, "pure sky still iterates over eight palette classes"
assert a.index('EYE_SKY_TILES[r]') < a.index('eye_tile_palette(row)')
assert 'p = eye_tile_palette(row);' in a, "live packer must call the direct palette scanner"
assert 'ant20_pal_entity:' in s and 'ret c' in s, "expected bounded native palette loop"
assert '*attrs++ = 15u' in a
print("Pure sky uses the direct baked path; mixed rows use the bounded native palette scanner")
