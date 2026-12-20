#!/usr/bin/env python3
"""Guard GBC ANT.EYE column scheduling against slow scalar loops."""
from pathlib import Path
main=Path("src/main.c").read_text()
render=Path("src/eye_render.c").read_text()
span=render.split("static void eye_fill_span(",1)[1].split("void view_col(",1)[0]
assert "__sdcccall(1) __naked" in span
assert span.split("eye19_span_group:",1)[1].split("eye19_span_group_check:",1)[0].count("ld (hl+), a")==8
assert span.count("ld b, (hl)")==1 and "pop hl\n    inc sp\n    jp (hl)" in span
assert "add a, #9" in span and "dec c\n    jr nz, eye19_span_tail" in span
cols=main.split("static void view_cols(",1)[1].split("// Moved to",1)[0]
assert cols.count("if (eye_sample(input)) break;")==3
assert "tile = (uint8_t)((c0 << 3) + (c0 << 2))" in cols and "tile += VR" in cols
assert "set_bkg_data(tile, VR, tcol);" in cols
print("eight-pixel spans and sequential tile IDs preserve three per-column input sample points")
