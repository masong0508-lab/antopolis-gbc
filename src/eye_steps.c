#ifdef __SDCC
#pragma bank 3
#endif
#include "eye_steps.h"

uint8_t eye_legal_leg(uint8_t heights[EYE_WORLD][EYE_WORLD],
                      uint8_t x, uint8_t y, int8_t dx, int8_t dy) {
  int8_t nx = (int8_t)x + dx, ny = (int8_t)y + dy, change;
  uint8_t from, to;
  if (nx < 0 || ny < 0 || nx >= EYE_WORLD || ny >= EYE_WORLD) return 0;
  from = heights[y][x];
  if (!from) return 0;
  to = heights[(uint8_t)ny][(uint8_t)nx];
  if (!to) return 0;
  change = (int8_t)to - (int8_t)from;
  return (uint8_t)(change >= -1 && change <= 1);
}

// Only for a blocked, cardinally adjacent goal. First try north for
// east/west goals, east for north/south goals, then the opposite side.
uint8_t eye_adjacent_detour(uint8_t heights[EYE_WORLD][EYE_WORLD],
                            uint8_t x, uint8_t y, uint8_t tx, uint8_t ty) {
  int8_t dx = (int8_t)tx - x, dy = (int8_t)ty - y;
  int8_t sx = dy ? 1 : 0, sy = dx ? -1 : 0;
  for (uint8_t i = 0; i < 2; ++i, sx = -sx, sy = -sy) {
    uint8_t side_x = (uint8_t)(x + sx), side_y = (uint8_t)(y + sy);
    if (!eye_legal_leg(heights, x, y, sx, sy) ||
        !eye_legal_leg(heights, side_x, side_y, dx, dy)) continue;
    // For a diagonal from the side, the two clearance cells are the
    // ramp and our starting cell. The sidestep is legal in reverse.
    if (eye_legal_leg(heights, side_x, side_y, dx - sx, dy - sy) ||
        eye_legal_leg(heights, (uint8_t)(tx + sx), (uint8_t)(ty + sy), -sx, -sy))
      return dy ? (sx > 0 ? 1u : 2u) : (sy > 0 ? 4u : 8u);
  }
  return 0;
}
