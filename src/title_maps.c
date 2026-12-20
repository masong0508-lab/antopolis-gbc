#pragma bank 2
#include <gb/gb.h>
#include <stdint.h>
#include <string.h>

void hand_map_name(uint8_t m, char *out) BANKED;
#define MAP_FONT_TILE 136
#define MAP_ROW 20
#define MAP_COUNT 7

// Prepare a packed tile card in bank 2; the caller restores interrupts
// before touching VRAM. The title scenery still occupies scratch 0..359.
static void map_text(uint8_t *out, const char *s, uint8_t width) {
  char c;
  while (width--) {
    c = *s == '\n' ? 0 : *s;
    if (c) ++s;
    if (c >= 'A' && c <= 'Z') *out++ = (uint8_t)(MAP_FONT_TILE + 11 + (c - 'A'));
    else if (c >= '0' && c <= '9') *out++ = (uint8_t)(MAP_FONT_TILE + 1 + (c - '0'));
    else if (c == ':') *out++ = MAP_FONT_TILE + 37;
    else if (c == '!') *out++ = MAP_FONT_TILE + 38;
    else if (c == '/') *out++ = MAP_FONT_TILE + 39;
    else *out++ = MAP_FONT_TILE;
  }
}

static const char tips[MAP_COUNT][17] = {
    "SCOUT BERRIES", "RAISE A CROSSING", "GUARD THE LINKS", "USE SAND LANES",
    "GUARD MID BRIDGE", "CLIMB SAND RAMPS", "LINK THE ISLANDS"
  };

void title_map_tiles(uint8_t m, uint8_t *out) BANKED {
  static const char briefs[MAP_COUNT][19] = {
    "A NEW WORLD", "CROSS THE MOAT", "ISLAND CAUSEWAYS", "WINDING PASSAGES",
    "NARROW CROSSING", "FOLLOW THE SPIRAL", "HOP BETWEEN PONDS"
  };
  char name[11];
  if (m >= MAP_COUNT) m = 0;
  hand_map_name(m, name);
  map_text(out, "SEL MAP:", 9);
  map_text(out + 9, name, 11);
  map_text(out + MAP_ROW, briefs[m], MAP_ROW);
  map_text(out + 2 * MAP_ROW, tips[m], 17);
  out[57] = (uint8_t)(MAP_FONT_TILE + 2 + m);
  out[58] = MAP_FONT_TILE + 39;
  out[59] = MAP_FONT_TILE + 1 + MAP_COUNT;
}

// Read-only access to the currently paused colony. No off-screen ticking,
// save fields, or messages are changed by preparing these 13 tile rows.
extern uint8_t gmap, mp, pl, qhp[2], stock[2], mana, appr, hcost[2], fcost;
extern uint16_t etk;

#define OROW(y) (out + ((y) - 3) * MAP_ROW)
static void num2(uint8_t *out, uint8_t n) {
  uint8_t tens = 0;
  if (n > 99u) n = 99u;
  // Division helpers are in fixed-call bank 1, not visible in bank 2.
  while (n >= 10u) { n -= 10u; ++tens; }
  out[0] = tens ? (uint8_t)(MAP_FONT_TILE + 1 + tens) : MAP_FONT_TILE;
  out[1] = (uint8_t)(MAP_FONT_TILE + 1 + n);
}
static uint8_t vote_secs(void) {
  uint16_t step;
  uint8_t seconds = 0;
  if (etk >= 450u) return 0;
  step = ((450u - etk) << 1) + 14u;
  while (step >= 15u) { step -= 15u; ++seconds; }
  return seconds;
}

extern const char HELP2[];
uint16_t colony_guide_tiles(uint8_t top, uint8_t *out) BANKED {
  const char *s = HELP2;
  uint8_t n = 0, r = 0, *row = out;
  uint16_t gold = 0;
  while (*s) {
    if (n >= top && r < 13u) {
      if (*s == '#') { ++s; gold |= (uint16_t)1u << r; }
      map_text(row, s, MAP_ROW); row += MAP_ROW;
      ++r;
    }
    while (*s && *s != '\n') ++s;
    if (*s) ++s;
    ++n;
  }
  while (r < 13u) { map_text(row, "", MAP_ROW); row += MAP_ROW; ++r; }
  out[260] = n;
  num2(out + 261, top + 13u);
  out[263] = MAP_FONT_TILE + 39;
  num2(out + 264, n);
  return gold;
}

void colony_orders_tiles(uint8_t *out) BANKED {
  char name[11];
  uint8_t m = gmap < MAP_COUNT ? gmap : 0;
  uint8_t i = pl & 1u;
  hand_map_name(m, name);
  map_text(OROW(3), "COLONY ORDERS", MAP_ROW);
  map_text(OROW(4), "MAP:", 5);
  map_text(OROW(4) + 5, name, MAP_ROW - 5);
  map_text(OROW(5), tips[m], MAP_ROW);
  map_text(OROW(6), "", MAP_ROW);
  map_text(OROW(7), i ? "YOU ARE RED" : "YOU ARE BLACK", MAP_ROW);
  map_text(OROW(8), "QUEENS YOU 0 FOE 0", MAP_ROW);
  OROW(8)[11] = (uint8_t)(MAP_FONT_TILE + 1 + qhp[i]);
  OROW(8)[17] = (uint8_t)(MAP_FONT_TILE + 1 + qhp[i ^ 1]);
  map_text(OROW(9), "MANA    FOOD", MAP_ROW);
  num2(OROW(9) + 5, mana);
  num2(OROW(9) + 13, stock[i]);
  map_text(OROW(10), "HATCH NEEDS 0 FOOD", MAP_ROW);
  OROW(10)[12] = (uint8_t)(MAP_FONT_TILE + 1 + hcost[i]);
  map_text(OROW(11), "FLOOD COST 0 MANA", MAP_ROW);
  OROW(11)[11] = (uint8_t)(MAP_FONT_TILE + 1 + fcost);
  map_text(OROW(12), "RAISE OR LOWER 1 MP", MAP_ROW);
  if (mp) {
    map_text(OROW(13), "VERSUS: NO ELECTION", MAP_ROW);
    map_text(OROW(14), "KEEP YOUR QUEEN SAFE", MAP_ROW);
  } else {
    map_text(OROW(13), "APPROVAL", MAP_ROW);
    num2(OROW(13) + 9, appr);
    map_text(OROW(14), "VOTE IN    GAME SEC", MAP_ROW);
    num2(OROW(14) + 8, vote_secs());
  }
  map_text(OROW(15), "DEFEAT THE RIVAL", MAP_ROW);
}

// Same GB is local pass-and-play: show the incoming player's read-only
// snapshot before accepting START, with no further world or turn ticks.
void colony_handoff_tiles(uint8_t *out) BANKED {
  char name[11];
  uint8_t m = gmap < MAP_COUNT ? gmap : 0;
  uint8_t side = pl & 1u, x;
  hand_map_name(m, name);
  for (x = 0; x < MAP_ROW; ++x) OROW(3)[x] = 203;  // shared separator art
  map_text(OROW(4), "MAP:", 5);
  map_text(OROW(4) + 5, name, MAP_ROW - 5);
  map_text(OROW(5), tips[m], MAP_ROW);
  map_text(OROW(6), side ? "P2 RED: YOUR TURN" : "P1 BLACK: YOUR TURN", MAP_ROW);
  map_text(OROW(7), "", MAP_ROW);
  map_text(OROW(8), "PASS THE GB", MAP_ROW);
  map_text(OROW(9), "", MAP_ROW);
  map_text(OROW(10), "PRESS START", MAP_ROW);
  map_text(OROW(11), "QUEENS YOU 0 FOE 0", MAP_ROW);
  OROW(11)[11] = (uint8_t)(MAP_FONT_TILE + 1 + qhp[side]);
  OROW(11)[17] = (uint8_t)(MAP_FONT_TILE + 1 + qhp[side ^ 1]);
  map_text(OROW(12), "MANA    FOOD", MAP_ROW);
  num2(OROW(12) + 5, mana);
  num2(OROW(12) + 13, stock[side]);
  map_text(OROW(13), "", MAP_ROW);
  map_text(OROW(14), "HOLD SEL UP: HOME", MAP_ROW);
}

// ANT EYE's six readable rows remain in VRAM bank 0. The 240 viewport
// tiles keep the same column-major IDs used by the ROM3 pattern uploader.
// Do not clear viewport attributes: each completed ray replaces its own.
void eye_entry_tiles(uint8_t *out) BANKED {
  uint8_t x, y, id, *dst = out + 40;
  map_text(out, "ANT EYE ANT   DIR", MAP_ROW);
  map_text(out + 20, "", MAP_ROW);
  for (y = 0; y < 12u; ++y) {
    for (x = 0, id = y; x < MAP_ROW; ++x, id += 12u) *dst++ = id;
  }
  map_text(out + 280, "", MAP_ROW);
  map_text(out + 300, "UP/DN WALK L/R TURN", MAP_ROW);
  map_text(out + 320, "A NEXT ANT  B BITE", MAP_ROW);
  map_text(out + 340, "SEL SCENT  START MAP", MAP_ROW);
  memset(out + 360, 2, 20); // header
  memset(out + 380, 1, 20); // ahead
  memset(out + 400, 2, 20); // feedback
  memset(out + 420, 1, 40); // movement and actions
  memset(out + 460, 2, 20); // scent / return
}
