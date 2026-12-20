#!/usr/bin/env python3
"""Verify sparse updates reproduce the actual title scenery's original scan."""
from pathlib import Path
import ast
import re
main = Path("src/main.c").read_text()
source = Path("src/text2.c").read_text().split("const char SCN2[] =", 1)[1].split(";", 1)[0]
scenery = "".join(ast.literal_eval(row) for row in re.findall(r'"(?:[^"\\]|\\.)*"', source))
expected = [(i % 20, i // 20) for i, c in enumerate(scenery[:220]) if c == "*"]
assert expected, "Fixture must have bright stars"
twinkle = main.split("static void twinkle(", 1)[1].split("static uint8_t tfr", 1)[0]
assert "SCN(" not in twinkle, "Title still searches 220 cells every twinkle"
compiled = re.search(r"stars\[\]\[2\] = \{(.*?)\};", twinkle, flags=re.S)
stars = [tuple(map(int, pair)) for pair in re.findall(r"\{(\d+),\s*(\d+)\}", compiled[1])]
for phase in range(2):
    assert [(x, y, ((x+y)&1)^phase) for x,y in stars] == [
        (x, y, ((x+y)&1)^phase) for x,y in expected], (stars, expected)
print(f"GBC title writes: {len(stars)} star positions instead of scanning 220 scene cells; both phases match")
