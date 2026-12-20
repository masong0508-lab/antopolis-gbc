#!/usr/bin/env python3
"""Guard GBC ANT.EYE column scheduling against slow scalar loops."""
from pathlib import Path
main=Path("src/main.c").read_text()
render=Path("src/eye_render.c").read_text()
span=render.split("static void eye_fill_span(",1)[1].split("void view_col(",1)[0]
assert "while (count >= 4u)" in span and span.count("*dst++ = color;") >= 5, "spans still branch once per pixel"
cols=main.split("static void view_cols(",1)[1].split("// Moved to",1)[0]
assert cols.count("eye_sample(input);")==3
assert "tile = (uint8_t)((c0 << 3) + (c0 << 2))" in cols and "tile += VR" in cols
assert "set_bkg_data(tile, VR, tcol);" in cols
print("four-pixel spans and sequential tile IDs preserve three per-column input sample points")
