#ifndef ANTOPOLIS_EYE_STEPS_H
#define ANTOPOLIS_EYE_STEPS_H
#include <stdint.h>
// Visible compass labels are coarser than the 16 ray-march headings.
#define EYE_BEARING(angle) ((((angle) + (((angle) & 4u) != 0)) & 15u) >> 1)

#define EYE_WORLD 32
// Near calls shared by the ROM3 navigation and HUD modules.
uint8_t eye_legal_leg(uint8_t heights[EYE_WORLD][EYE_WORLD],
                      uint8_t x, uint8_t y, int8_t dx, int8_t dy);
uint8_t eye_adjacent_detour(uint8_t heights[EYE_WORLD][EYE_WORLD],
                            uint8_t x, uint8_t y, uint8_t tx, uint8_t ty);
#endif
