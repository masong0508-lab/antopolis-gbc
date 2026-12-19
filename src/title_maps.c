#pragma bank 2
#include <gb/gb.h>
#include <stdint.h>

// Packed off the fixed ROM bank; title also copies names from this bank.
void title_map_brief(uint8_t m, char *out) BANKED {
  static const char briefs[7][20] = {
    "A NEW WORLD        ", "CROSS THE MOAT     ", "ISLAND CAUSEWAYS   ",
    "WINDING PASSAGES   ", "NARROW CROSSING    ", "FOLLOW THE SPIRAL  ", "HOP BETWEEN PONDS  "
  };
  const char *p = briefs[m < 7u ? m : 0];
  while ((*out++ = *p++)) {}
}
