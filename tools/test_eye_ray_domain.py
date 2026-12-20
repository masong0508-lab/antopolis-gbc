#!/usr/bin/env python3
"""The ray's fixed-point map guard preserves inside and outside cases."""
from pathlib import Path
import re

source = (Path(__file__).resolve().parents[1] / "src/eye_render.c").read_text()
ray = source.split("void view_col(", 1)[1].split("void eye_pack_column(", 1)[0]
extract = r"x = \(uint8_t\)\(\(uint16_t\)px >> 8\);\s*y = \(uint8_t\)\(\(uint16_t\)py >> 8\);"
assert re.search(extract + r"\s*if \(\(x \| y\) >= W\) break;\s*h = hgt\[y\]\[x\];", ray), (
    "check unsigned map high bytes before the first map access")
assert "#define W 32" in source and "#define H W" in source
assert "#if W != 32 || H != 32 || VR * 8 != 96" in source
# Every 16-bit coordinate, including signed wrap, and every pair of high bytes.
for raw in range(65536):
    signed = raw if raw < 32768 else raw - 65536
    assert (0 <= signed < 8192) == ((raw >> 8) < 32)
for x in range(256):
    for y in range(256):
        assert ((x | y) < 32) == (x < 32 and y < 32)
print("Original ray bounds preserved for all 65,536 coordinates and 65,536 axis-byte pairs")
blank = source.split("static void eye_blank_column(void) __naked {", 1)
assert len(blank) == 2, "the dedicated bounded sky clear is not wired"
asm = blank[1].split("__endasm", 1)[0]
assert "ld hl, #_cls" in asm and "xor a" in asm
import re
groups = int(re.search(r"ld c, #([0-9]+)", asm)[1])
assert groups * asm.count("ld (hl+), a") == 96
assert groups == 4
assert "push bc" in asm and "pop bc" in asm
assert "dec c" in asm and "jr nz, 00100$" in asm
assert "eye_blank_column();" in ray and "eye_fill_span(0, VR * 8, 0);" not in ray
print("Dedicated column clear covers exactly 96 bytes, no bank crossings")
