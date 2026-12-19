#pragma bank 2
#include <gb/gb.h>
#include <stdint.h>

void hand_map_name(uint8_t m, char *out) BANKED;
#define MAP_FONT_TILE 136
#define MAP_ROW 20
#define MAP_COUNT 7

// Prepare a packed tile card in bank 2; the caller restores interrupts
// before touching VRAM. The title scenery still occupies scratch 0..359.
static void map_text(uint8_t *out, const char *s, uint8_t width) {
  char c;
  while (width--) {
    c = *s;
    if (c) ++s;
    if (c >= 'A' && c <= 'Z') *out++ = (uint8_t)(MAP_FONT_TILE + 11 + (c - 'A'));
    else if (c >= '0' && c <= '9') *out++ = (uint8_t)(MAP_FONT_TILE + 1 + (c - '0'));
    else if (c == ':') *out++ = MAP_FONT_TILE + 37;
    else if (c == '/') *out++ = MAP_FONT_TILE + 39;
    else *out++ = MAP_FONT_TILE;
  }
}

void title_map_tiles(uint8_t m, uint8_t *out) BANKED {
  static const char briefs[MAP_COUNT][19] = {
    "A NEW WORLD", "CROSS THE MOAT", "ISLAND CAUSEWAYS", "WINDING PASSAGES",
    "NARROW CROSSING", "FOLLOW THE SPIRAL", "HOP BETWEEN PONDS"
  };
  static const char tips[MAP_COUNT][17] = {
    "SCOUT BERRIES", "RAISE A CROSSING", "GUARD THE LINKS", "USE SAND LANES",
    "GUARD MID BRIDGE", "CLIMB SAND RAMPS", "LINK THE ISLANDS"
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
