#!/usr/bin/env python3
"""Hand-made 32x32 maps shared with the GBA port (antopolis-gba tools/hand_maps.py).
Writes src/hand_maps.c: 2-bit heights, berry squares and both nests, in ROM bank 2.
Letters: w water, s sand, g grass, h hill, f grass with berries, Y your nest, R red nest."""
import sys
MAPS = [
  ('THE MOAT', 'ONE GATE INTO THE RED FORT', [
    'ggggggggggggggggggggggggwggggggg',
    'gggggggggggggggggggggwwwwwwwgggg',
    'gggggggggggggggggggwwwwwwwwwwwgg',
    'gggggggggggghgggggwwwssshssswwwg',
    'gggggggggghhhhhgggwwshhhhhhhswwg',
    'gggggggggghhhhhggwwshhhhhhhhhsww',
    'ggggggggghhhhhhhgwwshhhhghhhhsww',
    'gggggggggghhhhhsssssghhggghhhsww',
    'gggggfgggghhhhhsssssghggRgghhhww',
    'gggggggggggghggggwwshhhggghhhsww',
    'gggggggggggggggggwwshhhhghhhhsww',
    'gggggggggggggggggwwshhhhhhhhhsww',
    'ggggggwgggggggggggwwshhhhhhhswwg',
    'gggggwwwggggggggggwwwssshssswwwg',
    'ggggwwwwwgfggggggggwwwwwwwwwwwgg',
    'gggggwwwgggggggggggggwwwwwwwgggg',
    'ggggggwgggggggggggggggggwggggggg',
    'gggggggggggggggggggggggggggggggg',
    'ggggggggggggggggggggfggggggggggg',
    'ggggggggggggggggggggggggggghgggg',
    'ggggggggfgggggggggggggggghhhhhgg',
    'ggggggggggggggggggggggggghhhhhgg',
    'gggggggggggggggggggggggghhhhhhhg',
    'ggggggggggggggggggggggggghhhhhgg',
    'ggggggggggggggfgggggggggghhhhhgg',
    'ggggggggggggggggggggggggggfhgggg',
    'ggggYggggggggggggggggggggggggggg',
    'gggggggggggggggggggggggggggggggg',
    'gggggggggggggggggggggggggggggggg',
    'gggggggggggggggggggggggggggggggg',
    'gggggggggggggggggggggggggggggggg',
    'gggggggggggggggggggggggggggggggg',
  ]),
  ('TWIN ISLES', 'ONE THIN BRIDGE', [
    'wwwwwwwwwwwwwwwwwssssssgssssssww',
    'wwwwwwwwwwwwwwwwssssgggggggssssw',
    'wwwwwwwwwwwwwwwsssgggggggggggsss',
    'wwwwwwwwwwwwwwwssgggggggghggggss',
    'wwwwwwwwwwwwwwsssggggggghhhgggss',
    'wwwwwwwwwwwwwwssggggggghhhhRgggs',
    'wwwwwwwwwwwwwwssgggggggghhhggggs',
    'wwwwwwwwwwwwwwssggggggggghgggggs',
    'wwwwwwwwwwwwwssggggggggggggggggg',
    'wwwwwwwwwwwwwwssgggggggggggggggs',
    'wwwwwwwwwwwwwwssgggggggggggggggs',
    'wwwwwwwwwwwwwwssgggggggggggfgggs',
    'wwwwwwwwwwwwwwsssggssfggggggggss',
    'wwwwwwwwswwwwwwssgssggggggggggss',
    'wwwwssssssssswwssssggggggggggsss',
    'wwssssssgsssssswssssgggggggssssw',
    'wssssgggggggsssfsssssssgssssssww',
    'sssgggggggggggssswwssssssssswwww',
    'ssggggggggfggsssswwwwwwswwwwwwww',
    'ssggggggggggssgssswwwwwwwwwwwwww',
    'sgggfgggggggggggsswwwwwwwwwwwwww',
    'sgggggggggggggggsswwwwwwwwwwwwww',
    'sgggggggggggggggsswwwwwwwwwwwwww',
    'gggggggggggggggggsswwwwwwwswwwww',
    'sggggghgggggggggsswwwwwwssgsswww',
    'sgggghhhggggggggsswwwwwwsgggswww',
    'sgggYhhhhgggggggsswwwwwsggfggsww',
    'ssggghhhgggggggssswwwwwwsgggswww',
    'ssgggghggggggggsswwwwwwwssgsswww',
    'sssgggggggggggssswwwwwwwwwswwwww',
    'wssssgggggggsssswwwwwwwwwwwwwwww',
    'wwssssssgsssssswwwwwwwwwwwwwwwww',
  ]),
  ('THE MAZE', 'STAY ON THE PATHS', [
    'hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh',
    'hssssssssssssssssssssssssssssssh',
    'hssssssssssssssssssssssssssssssh',
    'hsshhhhsshhhhsshhhhsshhhhshhhhhh',
    'hsshhhhsshhhhsshhhhsshhhhshhhhhh',
    'hssssssssfsssssssssssssssssRsssh',
    'hssssssssssssssssssssssgsssssssh',
    'hsshhhhsshhhhhhhhhhsshhhhsshhhhh',
    'hsshhhhsshhhhhhhhhhsshhhhsshhhhh',
    'hssssssssssssssssssssssssssfsssh',
    'hssssgsssssssssssssssssssssssssh',
    'hsshhhhsshhhhsshhhhshhhhhsshhhhh',
    'hsshhhhsshhhhsshhhhshhhhhsshhhhh',
    'hssssssssssssssfsssssssssssssssh',
    'hssssssssssssssssssssssssssssssh',
    'hsshhhhshhhhhsshhhhsshhhhsshhhhh',
    'hsshhhhshhhhhsshhhhsshhhhsshhhhh',
    'hssfsssssssssssssssssssssssssssh',
    'hssssssssssssssssssssssssssssssh',
    'hsshhhhsshhhhsshhhhsshhhhsshhhhh',
    'hsshhhhsshhhhsshhhhsshhhhsshhhhh',
    'hssssssssssssssssssssfsssssssssh',
    'hssssssssssgsssssssssssssssssssh',
    'hsshhhhsshhhhsshhhhsshhhhhhhhhhh',
    'hsshhhhsshhhhsshhhhsshhhhhhhhhhh',
    'hssssssssssssssssssssssssssssssh',
    'hsssYssssssssssssssssssssssssssh',
    'hshhhhhsshhhhsshhghsshhhhsshhhhh',
    'hshhhhhsshhhhsshhhhsshhhhsshhhhh',
    'hssssssssssssssssssssssssssssssh',
    'hssssssssssssssssssssssssssssssh',
    'hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh',
  ]),
  ('HOURGLASS', 'MEET IN THE MIDDLE', [
    'wwwwwwwwwwwwwwwwwwwwsggggggggggg',
    'wwwwwwwwwwwwwwwwwwwsgggggggggggg',
    'wwwwwhwwwwwwwwwwwwwsgggggggggggg',
    'wwwhhhhhwwwwwwwwwwwsgggggggggggg',
    'wwwhhhhhwwwwwwwwwwsggggggggggggg',
    'wwhhhhhhhwwwwwwwwwsggggggggRgggg',
    'wwwhhhhhwwwwwwwwwwsggggggggggggg',
    'wwwhhhhhwwwwwwwwwsgggggggggggggg',
    'wwwwwhwwwwwwwwwwwsgggggggggggggg',
    'wwwwwwwwwwwwwwwwwsgggggfgggggggg',
    'wwwwwwwwwwwwwwwwsggggggggggggggg',
    'wwwwwwwwwwwwwwwwsggggggggggggggs',
    'wwwwwwwwwwwwwwwwsgggggggggggsssw',
    'wwwwwwwwwwwwwwwsggfggggggssswwww',
    'wwwwwwwwwwwwwwwsggggggssswwwwwww',
    'wwwwwwwwwwwwwssgfggssswwwwwwwwww',
    'wwwwwwwwwwsssggfgsswwwwwwwwwwwww',
    'wwwwwwwsssggggggswwwwwwwwwwwwwww',
    'wwwwsssggggggfggswwwwwwwwwwwwwww',
    'wsssgggggggggggswwwwwwwwwwwwwwww',
    'sggggggggggggggswwwwwwwwwwwwwwww',
    'gggggggggggggggswwwwwwwwwwwwwwww',
    'ggggggggfgggggswwwwwwwwwwwwwwwww',
    'ggggggggggggggswwwwwwwwwwwhwwwww',
    'ggggggggggggggswwwwwwwwwhhhhhwww',
    'gggggggggggggswwwwwwwwwwhhhhhwww',
    'ggggYggggggggswwwwwwwwwhhhhhhhww',
    'gggggggggggggswwwwwwwwwwhhhhhwww',
    'ggggggggggggswwwwwwwwwwwhhhhhwww',
    'ggggggggggggswwwwwwwwwwwwwhwwwww',
    'ggggggggggggswwwwwwwwwwwwwwwwwww',
    'gggggggggggswwwwwwwwwwwwwwwwwwww',
  ]),
  ('THE SPIRAL', 'CLIMB TO THE RED QUEEN', [
    'gggggggggggggggggggggggggggggggg',
    'ggggggggggggggggggggsggggggggggg',
    'ggggggggggggggggsssssssssggggggg',
    'ggggggggggggggsssssshssssssggggg',
    'gggggggggggggssshhhhghhhhsssgggg',
    'ggggggggggggssshhhhhghhhhhsssggg',
    'gggggggggggssshhhssssssshhhsssgg',
    'gggggggggggsshhhsssshsssshhhssgg',
    'gggggfggggsshhhsshhhfhhhsshhhssg',
    'ggggggggggsshhsshhhhshhhhsshhssg',
    'ggggggggggsshhsshhsshsshhsshhssg',
    'ggggggggggsshhsshhshhhshhsshhssg',
    'ggggggwgggghhsshhshhRhhshggshhss',
    'gggggwwwggsshhsshhshhhshhsshhssg',
    'ggggwwwwwgsshhsshhssgsshhsshhssg',
    'gggggwwwggsshhsshhhhghhhhsshhssg',
    'ggggggwgggsshhhsshhhhhhhsshhhssg',
    'gggggggggggsshhhsssshsssshhhssgg',
    'gggggggggggssshhhssssssshhhsssgg',
    'ggggggggggggssshhhhhshhhhhsssggg',
    'gggggggfgggggssshhhhhhhhhsssgggg',
    'ggggggggggggggsssssshssssssggggg',
    'ggggggggggggggggsssssssssggggggg',
    'ggggggggggggggggggggsggggggggfgg',
    'gggggggggggggggggggggggggggggggg',
    'gggggggggggggggggggggggggggggggg',
    'ggggYgggggggggfggggggggggggggggg',
    'ggggggggggggggggggggggggggfggggg',
    'gggggggggggggggggggggggggggggggg',
    'gggggggggggggggggggggggggggggggg',
    'gggggggggggggggggggggggggggggggg',
    'gggggggggggggggggggggggggggggggg',
  ]),
  ('POND HOP', 'STEPPING STONES TO THE RED', [
    'wwwwwwwwwwwwwwwwwwwwwwsggggggggg',
    'wwwwwwwwwwwwwwwwwwwwwwsggggghggg',
    'wwwwwwwwwwwwwwwwwwwwwwsgggghhhgg',
    'wwwwwwwwwwwwwwwwwwwwwwsggghhhhhg',
    'wwwwwwwwwwwwwwwwwwwwwwsgggghhhgg',
    'wwwwwwwwwwwwwwwwwwwwwwsggggRhggg',
    'wwwwwwwwwwwwwwwwwwwwwwsggggggggg',
    'wwwwwwwwwwwwwwwwwwswwwsggggggggg',
    'wwwwwwwwwwwwwwwwwssswwsggggggggg',
    'wwwwwwwwwwwwwwwwssfssssggggggggg',
    'wwwwwwwwwwwwwwwwwssswwssssssssss',
    'wwwwwwwwwwwwwwswwwswwwssswwwwwww',
    'wwwwwwwwwwwwwssswwswwssfsswwwwww',
    'wwwwwwwwwwwwssfssssswwssswwwwwww',
    'wwwwwwwwwwwwwssswwssswwswwwwwwww',
    'wwwwwwwwswwwwwswwssfsswwwwwwwwww',
    'wwwwwwwssswwwwswwwssswwwwwwwwwww',
    'wwwwwwssfsssssswwwwswwwwwwwwwwww',
    'wwwwwwwssswwssswwwwwwwwwwwwwwwww',
    'wwwwwwwwswwssfsswwwwwwwwwwwwwwww',
    'wwwwwwwwswwwssswwwwwwwwwwwwwwwww',
    'ssssssssssswwswwwwwwwwwwwwwwwwww',
    'ggggggggggswwwwwwwwwwwwwwwwwwwww',
    'ggggggggggswwwwwwwwwwwwwwwwwwwww',
    'ggggggggggswwwwwwwwwwwwwwwwswwww',
    'ggghggggggswwwwwwwwwwwwwwwssswww',
    'gghhYgggggswwwwwwwwwwwwwwssfssww',
    'ghhhhhggggswwwwwwwwwwwwwwwssswww',
    'gghhhgggggswwwwwwwwwwwwwwwwswwww',
    'ggghggggggswwwwwwwwwwwwwwwwwwwww',
    'ggggggggggswwwwwwwwwwwwwwwwwwwww',
    'ggggggggggswwwwwwwwwwwwwwwwwwwww',
  ]),
]

H = {'w': 0, 's': 1, 'g': 2, 'f': 2, 'Y': 2, 'R': 2, 'h': 3}

def pack(rows):
    b = []
    for r in rows:
        for x in range(0, 32, 4):
            b.append(H[r[x]] | H[r[x + 1]] << 2 | H[r[x + 2]] << 4 | H[r[x + 3]] << 6)
    return b

def main(path='src/hand_maps.c'):
    assert len(MAPS) <= 7
    o = ['// Generated by tools/make_hand_maps.py: do not edit by hand.',
         '// Hand-made maps for the title MAP choice (1..%d; 0 is a random world).' % len(MAPS),
         '// Lives in ROM bank 2. Callers keep the bank-1 music interrupt off while a',
         '// BANKED routine here runs (as for the bank-3 terrain helpers).',
         '#ifndef HAND_MAPS_HOST_TEST', '#pragma bank 2', '#include <gb/gb.h>', '#else', '#define BANKED', '#endif',
         '#include <stdint.h>', '', '#define HAND_MAPS %d' % len(MAPS), '']
    names = []
    for i, (n, d, rows) in enumerate(MAPS):
        assert len(rows) == 32 and all(len(r) == 32 for r in rows), n
        o.append('static const uint8_t HM%d[256] = {%s};' % (i, ','.join('0x%02X' % v for v in pack(rows))))
        food = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == 'f']
        o.append('static const uint8_t HF%d[] = {%s0xFF};' % (i, ''.join('%d,%d,' % p for p in food)))
        y_ = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == 'Y']
        r_ = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == 'R']
        assert len(y_) == 1 and len(r_) == 1, n
        names.append((n, y_[0], r_[0]))
    o.append('static const uint8_t *const HMH[HAND_MAPS] = {%s};' % ','.join('HM%d' % i for i in range(len(MAPS))))
    o.append('static const uint8_t *const HMF[HAND_MAPS] = {%s};' % ','.join('HF%d' % i for i in range(len(MAPS))))
    o.append('static const uint8_t HMN[HAND_MAPS][4] = {%s};' % ','.join('{%d,%d,%d,%d}' % (a[0], a[1], b[0], b[1]) for _, a, b in names))
    o.append('static const char HMNAME[HAND_MAPS + 1][11] = {"RANDOM",%s};' % ','.join('"%s"' % n for n, _, _ in names))
    o.append(r"""
// Copies map m's name (0 = RANDOM) into out (11 bytes with the end mark).
void hand_map_name(uint8_t m, char *out) BANKED {
  const char *s = HMNAME[m <= HAND_MAPS ? m : 0];
  while ((*out++ = *s++)) {}
}
// Map m (1..HAND_MAPS): both nests always; with terrain, also the heights
// and the painted berry squares (everything else is cleared to no food).
void hand_map_load(uint8_t m, uint8_t terrain, uint8_t hgt[32][32],
                   uint8_t food[32][32], uint8_t nx[2], uint8_t ny[2]) BANKED {
  const uint8_t *p, *n;
  uint8_t x, y, b;
  if (!m || m > HAND_MAPS) return;
  m--;
  n = HMN[m];
  nx[0] = n[0]; ny[0] = n[1]; nx[1] = n[2]; ny[1] = n[3];
  if (!terrain) return;
  p = HMH[m];
  for (y = 0; y < 32; y++) for (x = 0; x < 32; x += 4) {
    b = *p++;
    hgt[y][x] = b & 3; hgt[y][x + 1] = (b >> 2) & 3;
    hgt[y][x + 2] = (b >> 4) & 3; hgt[y][x + 3] = b >> 6;
    food[y][x] = food[y][x + 1] = food[y][x + 2] = food[y][x + 3] = 0;
  }
  for (p = HMF[m]; *p != 0xFF; p += 2) food[p[1]][p[0]] = 1;
}""")
    open(path, 'w').write('\n'.join(o) + '\n')

if __name__ == '__main__':
    main(*sys.argv[1:])
