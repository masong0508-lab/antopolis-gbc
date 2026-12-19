#!/usr/bin/env python3
"""Hand-made map choice: generated data is current, unpacks exactly, and
every map has a walkable route between nests (one height step at a time,
no water) with at least three reachable berry squares."""
import subprocess, sys, tempfile
from collections import deque
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import make_hand_maps as M

root = Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory() as tmp:
    fresh = Path(tmp) / 'hand_maps.c'
    M.main(str(fresh))
    assert fresh.read_text() == (root / 'src/hand_maps.c').read_text(), 'src/hand_maps.c is stale: run tools/make_hand_maps.py'
    harness = Path(tmp) / 't.c'
    harness.write_text(r'''#include <stdio.h>
#include <stdint.h>
void hand_map_name(uint8_t m, char *out);
void hand_map_load(uint8_t m, uint8_t terrain, uint8_t hgt[32][32], uint8_t food[32][32], uint8_t nx[2], uint8_t ny[2]);
int main(void) { uint8_t h[32][32], f[32][32], nx[2], ny[2]; char n[11]; int m, x, y;
  for (m = 0; m <= 8; m++) { nx[0] = ny[0] = nx[1] = ny[1] = 99; for (y = 0; y < 32; y++) for (x = 0; x < 32; x++) h[y][x] = f[y][x] = 7;
    hand_map_name((uint8_t)m, n); printf("%s|%d %d %d %d|", n, nx[0], ny[0], nx[1], ny[1]);
    hand_map_load((uint8_t)m, 0, h, f, nx, ny); printf("%d %d %d %d %d|", nx[0], ny[0], nx[1], ny[1], h[0][0]);
    hand_map_load((uint8_t)m, 1, h, f, nx, ny);
    for (y = 0; y < 32; y++) for (x = 0; x < 32; x++) putchar('0' + h[y][x] + 4 * f[y][x]); putchar('\n'); }
  return 0; }
''')
    exe = Path(tmp) / 't'
    subprocess.run(['cc', '-DHAND_MAPS_HOST_TEST', '-o', str(exe), str(harness), str(root / 'src/hand_maps.c')], check=True)
    lines = subprocess.run([str(exe)], check=True, capture_output=True, text=True).stdout.splitlines()

H = {'w': 0, 's': 1, 'g': 2, 'f': 2, 'Y': 2, 'R': 2, 'h': 3}
assert lines[0].startswith('RANDOM|99 99 99 99|99 99 99 99 7|') and set(lines[0].split('|')[3]) == {'S'}, 'map 0 must leave the world alone'  # 7 + 4*7 untouched
assert lines[8].startswith('RANDOM|') and lines[7].startswith('RANDOM|'), 'out-of-range maps fall back to RANDOM'
fail = 0
for i, (name, desc, rows) in enumerate(M.MAPS, 1):
    got_name, _, nests, cells = lines[i].split('|')
    cells_s = ''.join(rows)
    yi, ri = cells_s.index('Y'), cells_s.index('R')
    assert got_name == name and len(name) <= 10, name
    assert nests.split()[:4] == [str(yi % 32), str(yi // 32), str(ri % 32), str(ri // 32)], (name, nests)
    want = ''.join(chr(ord('0') + H[c] + 4 * (c == 'f')) for c in cells_s)
    assert cells == want, f'{name}: heights or berries unpack wrongly'
    g = [[H[rows[y][x]] for x in range(32)] for y in range(32)]
    start = (yi % 32, yi // 32); seen = {start}; q = deque([start])
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < 32 and 0 <= ny < 32 and (nx, ny) not in seen and g[ny][nx] and abs(g[ny][nx] - g[y][x]) <= 1:
                seen.add((nx, ny)); q.append((nx, ny))
    food = [(x, y) for y in range(32) for x in range(32) if rows[y][x] == 'f']
    reach = sum(p in seen for p in food)
    ok = (ri % 32, ri // 32) in seen and reach >= 3
    fail += not ok
    print(f'GBC hand map {name:10s} route={"yes" if ok else "NO"} berries {reach}/{len(food)}')
sys.exit(1 if fail else 0)
