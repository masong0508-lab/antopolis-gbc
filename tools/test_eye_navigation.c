// Host regressions for bank-3 GBC first-person rules. No GBDK needed.
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../src/eye_navigation.h"
static uint8_t terrain[32][32], berries[32][32];

/* Frozen previous production route scan; compare actual behavior, not
   an alternative approximation. The same safe leg helper is exercised
   separately against the previous leg implementation. */
static uint8_t previous_legal_leg(uint8_t heights[EYE_WORLD][EYE_WORLD],
                             uint8_t x, uint8_t y, int8_t dx, int8_t dy) {
  int8_t nx = (int8_t)x + dx, ny = (int8_t)y + dy, change;
  if (nx < 0 || ny < 0 || nx >= EYE_WORLD || ny >= EYE_WORLD) return 0;
  if (!heights[y][x] || !heights[(uint8_t)ny][(uint8_t)nx]) return 0;
  change = (int8_t)heights[(uint8_t)ny][(uint8_t)nx] - (int8_t)heights[y][x];
  return (uint8_t)(change >= -1 && change <= 1);
}
static uint8_t previous_food_bearing(uint8_t heights[EYE_WORLD][EYE_WORLD],
                                uint8_t berries[EYE_WORLD][EYE_WORLD],
                                uint8_t vx, uint8_t vy) {
  uint8_t x, y, best = 255, d, leg, bearing = 0, seen = 0;
  uint8_t x0 = vx > EYE_NAV_RADIUS ? vx - EYE_NAV_RADIUS : 0;
  uint8_t x1 = vx < (31 - EYE_NAV_RADIUS) ? vx + EYE_NAV_RADIUS : 31;
  uint8_t y0 = vy > EYE_NAV_RADIUS ? vy - EYE_NAV_RADIUS : 0;
  uint8_t y1 = vy < (31 - EYE_NAV_RADIUS) ? vy + EYE_NAV_RADIUS : 31;
  // A berry underfoot always wins. Avoid scanning the preceding rows.
  if (berries[vy][vx] && heights[vy][vx]) return 0x90u;
#if EYE_NAV_RADIUS >= 1
  // A berry reachable in exactly one legal step beats a similarly
  // close berry that needs a detour. Check only four immediate cells,
  // preserving the old north/west/east/south row-order tie break.
  if (vy && berries[vy-1u][vx] && eye_legal_leg(heights,vx,vy,0,-1)) return 0x98u;
  if (vx && berries[vy][vx-1u] && eye_legal_leg(heights,vx,vy,-1,0)) return 0x92u;
  if (vx<31u && berries[vy][vx+1u] && eye_legal_leg(heights,vx,vy,1,0)) return 0x91u;
  if (vy<31u && berries[vy+1u][vx] && eye_legal_leg(heights,vx,vy,0,1)) return 0x94u;
  // ANT EYE supports diagonal walking too. A diagonal pickup that
  // passes both corner checks also takes only one move. Keep cardinal
  // pickups first, then prefer a real diagonal over a cliff detour.
  for (y = vy ? vy - 1u : vy; y <= (vy < 31u ? vy + 1u : vy); ++y) {
    if (y == vy) continue;
    for (x = vx ? vx - 1u : vx; x <= (vx < 31u ? vx + 1u : vx); ++x) {
      if (x == vx || !berries[y][x]) continue;
      leg = eye_food_first_leg(heights, vx, vy, x, y);
      if ((leg & 3u) && (leg & 12u)) return (uint8_t)(0x90u | leg);
    }
  }
#endif
  for (y = y0; y <= y1; y++) for (x = x0; x <= x1; x++) {
    if (!berries[y][x] || !heights[y][x]) continue;
    seen = 0x40u; // nearby food exists, even without a safe local bearing
    d = (uint8_t)((x > vx ? x - vx : vx - x) +
                  (y > vy ? y - vy : vy - y));
    if (d < best) {
      leg = eye_food_first_leg(heights, vx, vy, x, y);
      if (leg) {
        // Directly reachable adjacent berries were already checked.
        // Keep the old nearest-distance detour ordering as fallback.
        if (d == 1u) return (uint8_t)(0x90u | leg);
        best = d; bearing = leg;
      }
    }
  }
  /* The direction field uses bits 0..3. Spare bits 4/5 encode
     coarse proximity without another world scan, ray cast or RAM map.
     They are Manhattan DISTANCE bands, not promised travel times:
     NEAR <=4, MID 5..8, FAR >=9 squares. */
  return best == 255 ? seen : (uint8_t)(0x80u | bearing |
            (best <= 4u ? 0x10u : best >= 9u ? 0x20u : 0u));
}

/* Build the reference fruit map by walking OUT of each dry tile in every
   direction. This models actual arrivals without sharing the scan's incoming
   neighbor enumeration. Keep underfoot fruit even on isolated terrain. */
static uint8_t filtered_reference(uint8_t vx, uint8_t vy) {
  uint8_t reachable[32][32] = {{0}}, seen = 0;
  for (uint8_t y = 0; y < 32; ++y) {
    for (uint8_t x = 0; x < 32; ++x) {
      if (!terrain[y][x]) continue;
      if (berries[y][x] && abs((int)x - vx) <= EYE_NAV_RADIUS &&
          abs((int)y - vy) <= EYE_NAV_RADIUS) seen = 0x40u;
      for (uint8_t facing = 0; facing < 16; facing += 2) {
        uint8_t tx = x, ty = y;
        if (eye_try_step(terrain, &tx, &ty, facing, 1))
          reachable[ty][tx] = berries[ty][tx];
      }
    }
  }
  reachable[vy][vx] = berries[vy][vx];
  uint8_t prior = previous_food_bearing(terrain, reachable, vx, vy);
  return prior ? prior : seen;
}

static void test_food_ingress(void) {
  memset(terrain, 1, sizeof terrain);
  memset(berries, 0, sizeof berries);
  terrain[8][9] = 3;
  berries[8][9] = berries[11][8] = 1;
  assert(eye_food_bearing(terrain, berries, 8, 8) == 0x94u);
  berries[11][8] = 0;
  assert(eye_food_bearing(terrain, berries, 8, 8) == 0x40u);
  terrain[7][9] = 2;  // North, east up the ramp, then south onto the cliff.
  assert(eye_food_bearing(terrain, berries, 8, 8) == 0x98u);

  // The only possible entrance to this corner is the diagonal from (1,1).
  // Both side tiles are too high for the berry, but clear for that source.
  memset(terrain, 3, sizeof terrain);
  memset(berries, 0, sizeof berries);
  for (uint8_t edge = 0; edge < 2; ++edge) {
    uint8_t corner = edge ? 31 : 0, near = edge ? 30 : 1, scout = edge ? 28 : 3;
    terrain[corner][corner] = berries[corner][corner] = 1;
    assert(eye_food_bearing(terrain, berries, scout, scout) == 0x40u);
    terrain[near][near] = 2;
    assert(eye_food_bearing(terrain, berries, scout, scout) ==
           (edge ? 0x85u : 0x8Au));  // six tiles, MID, southeast/northwest
    berries[corner][corner] = 0;
  }
}

// Exercise the production food and home guides on the same real terrain.
extern void eye_ui_guide(char *,uint8_t,uint8_t,uint8_t,uint8_t,uint8_t,uint8_t);
uint8_t hgt[32][32];
static void expect_detour(int x, int y, int tx, int ty, unsigned bits,
                          const char *home) {
  char row[24];
  memcpy(hgt,terrain,sizeof hgt);
  eye_ui_guide(row,0,1,(uint8_t)x,(uint8_t)y,(uint8_t)tx,(uint8_t)ty);
  assert(strlen(row)==20 && !strncmp(row,home,strlen(home)));
  assert(eye_food_bearing(terrain,berries,(uint8_t)x,(uint8_t)y)==bits);
}

static void test_adjacent_arrival(void) {
  // The first side in the established tie order is north for E/W goals,
  // east for N/S goals. Rotate and mirror both height transitions.
  const int dx[4]={1,-1,0,0}, dy[4]={0,0,1,-1};
  for (int i=0;i<4;i++) for (int base=1;base<=3;base+=2) {
    int x=10,y=10,tx=x+dx[i],ty=y+dy[i];
    int sx=i<2?0:1,sy=i<2?-1:0;
    unsigned first=i<2?0x98:0x91,second=i<2?0x94:0x92;
    const char *first_label=i<2?"DETOUR: NORTH":"DETOUR: EAST";
    const char *second_label=i<2?"DETOUR: SOUTH":"DETOUR: WEST";
    memset(terrain,base,sizeof terrain);
    memset(berries,0,sizeof berries);
    berries[ty][tx]=1;
    terrain[ty][tx]=(uint8_t)(4-base);
    terrain[ty-sy][tx-sx]=2; // only the second ramp reaches the target
    expect_detour(x,y,tx,ty,second,second_label);
    terrain[ty+sy][tx+sx]=2; // both ramps reach it; retain tie order
    expect_detour(x,y,tx,ty,first,first_label);
    terrain[ty+sy][tx+sx]=terrain[ty-sy][tx-sx]=(uint8_t)base;
    terrain[y-sy][x-sx]=2; // diagonal from side, final cardinal leg too steep
    expect_detour(x,y,tx,ty,second,second_label);
    terrain[ty-sy][tx-sx]=0; // blocks clearance for that diagonal
    terrain[ty+dy[i]][tx+dx[i]]=2; // remote ingress cannot prove a local route
    expect_detour(x,y,tx,ty,0x40,"HOME: CHECK MAP");
    berries[y-2*dy[i]][x-2*dx[i]]=1; // alternate ordinary berry
    unsigned alternate[4]={0x92,0x91,0x98,0x94};
    expect_detour(x,y,tx,ty,alternate[i],"HOME: CHECK MAP");
    terrain[y][x]=0;
    expect_detour(x,y,tx,ty,0x40,"HOME: CHECK MAP");
  }
  memset(terrain,1,sizeof terrain);
  memset(berries,0,sizeof berries);
  terrain[0][1]=3; berries[0][1]=1; terrain[1][1]=2;
  expect_detour(0,0,1,0,0x94,"DETOUR: SOUTH");
  terrain[0][1]=0;
  expect_detour(0,0,1,0,0,"HOME: CHECK MAP");
}

static uint32_t diff_rng = 0x4d915ab3u;
static uint32_t diff_next(void) {
  diff_rng ^= diff_rng << 13; diff_rng ^= diff_rng >> 17; diff_rng ^= diff_rng << 5;
  return diff_rng;
}
static void test_food_scan_equivalence(void) {
  unsigned cases=0, legs=0;
  static const uint8_t pos[5]={0,1,15,30,31};
  for(unsigned ix=0;ix<5;ix++)for(unsigned iy=0;iy<5;iy++)
    for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++)
      for(unsigned h=0;h<4;h++)for(unsigned n=0;n<4;n++) {
        uint8_t x=pos[ix],y=pos[iy];
        int tx=x+dx,ty=y+dy;
        memset(terrain,0,sizeof terrain);
        terrain[y][x]=(uint8_t)h;
        if(tx>=0&&tx<32&&ty>=0&&ty<32) terrain[ty][tx]=(uint8_t)n;
        assert(eye_legal_leg(terrain,x,y,(int8_t)dx,(int8_t)dy)==
               previous_legal_leg(terrain,x,y,(int8_t)dx,(int8_t)dy));
        ++legs;
      }
  for(unsigned world=0;world<12000;world++){
    unsigned kind=world%6;
    for(unsigned y=0;y<32;y++)for(unsigned x=0;x<32;x++){
      terrain[y][x]=(uint8_t)(kind==0?1:kind==1?0:diff_next()&3u);
      berries[y][x]=(uint8_t)(kind==2?0:kind==3?1:diff_next()%(kind==4?97u:9u)==0);
    }
    uint8_t x=(uint8_t)(world%4==0?0:world%4==1?31:diff_next()&31u);
    uint8_t y=(uint8_t)(world%5==0?0:world%5==1?31:diff_next()&31u);
    // The old oracle describes the unchanged policy. Isolate it from the
    // new blocked-cardinal policy covered by the hand-checked maps above.
    for (int j=0;j<4;j++) {
      const int dx[4]={1,-1,0,0}, dy[4]={0,0,1,-1};
      int tx=x+dx[j],ty=y+dy[j];
      if (tx>=0 && tx<32 && ty>=0 && ty<32 &&
          !previous_legal_leg(terrain,x,y,dx[j],dy[j])) berries[ty][tx]=0;
    }
    uint8_t prior=filtered_reference(x,y);
    assert(eye_food_bearing(terrain,berries,x,y)==prior);
    ++cases;
  }
  printf("GBC food guidance: %u exact bounded-world scan comparisons and %u movement-leg checks PASS\n",cases,legs);
}

int main(void) {
  uint8_t x, y, bearing, i;
  test_adjacent_arrival();
  test_food_ingress();
  memset(terrain, 1, sizeof terrain);
  for (i = 0; i < 16; i++) {
    x = 10; y = 10;
    assert(eye_try_step(terrain, &x, &y, i, 1));
    assert(x == (uint8_t)(10 + EYE_DX[i]));
    assert(y == (uint8_t)(10 + EYE_DY[i]));
    assert(eye_try_step(terrain, &x, &y, i, -1));
    assert(x == 10 && y == 10);
  }
  // Cannot walk off map even when the camera faces the boundary.
  x = 0; y = 0;
  assert(!eye_try_step(terrain, &x, &y, 8, 1));
  assert(x == 0 && y == 0);
  // A still-alive worker waiting for its AI drowning slice cannot use
  // paused first-person movement or biting to escape its submerged cell.
  x = 10; y = 10; terrain[10][10] = 0;
  assert(!eye_try_step(terrain, &x, &y, 0, 1));
  assert(x == 10 && y == 10);
  assert(!eye_try_step(terrain, &x, &y, 0, -1));
  assert(!eye_attack_target(terrain, x, y, 0, &x, &y));
  assert(x == 10 && y == 10);
  terrain[10][10] = 1;
  // Prevent diagonal corner cutting through water and cliffs.
  x = 10; y = 10;
  terrain[10][11] = 0;
  assert(!eye_try_step(terrain, &x, &y, 2, 1));
  terrain[10][11] = 1;
  terrain[11][11] = 3;
  assert(!eye_try_step(terrain, &x, &y, 2, 1));
  terrain[11][11] = 1;
  assert(eye_try_step(terrain, &x, &y, 2, 1));
  assert(x == 11 && y == 11);
  // Attack uses exactly the same direction as a forward step but never
  // changes the attacking ant's position. Blocked diagonal corners, water,
  // cliff jumps and edges must never allow a bite through geometry.
  x = 10; y = 10;
  assert(eye_attack_target(terrain, x, y, 2, &x, &y));
  assert(x == 11 && y == 11);
  x = 10; y = 10; terrain[10][11] = 0;
  assert(!eye_attack_target(terrain, x, y, 2, &x, &y));
  assert(x == 10 && y == 10);
  terrain[10][11] = 1;
  assert(eye_attack_target(terrain, x, y, 0, &x, &y));
  assert(x == 11 && y == 10);
  x = 0; y = 0;
  assert(!eye_attack_target(terrain, x, y, 8, &x, &y));
  // The ANT EYE target HUD must agree with the real movement and bite
  // collision rules and identify real objects, not imaginary 3D markers.
  memset(berries, 0, sizeof berries);
  assert(eye_ahead_kind(terrain, berries, 0, 0, 8) == 0); // edge
  terrain[10][11] = 0;
  assert(eye_ahead_kind(terrain, berries, 10, 10, 0) == 1); // water
  terrain[10][11] = 3;
  assert(eye_ahead_kind(terrain, berries, 10, 10, 0) == 2); // high step
  terrain[10][11] = 1;
  assert(eye_ahead_kind(terrain, berries, 10, 10, 0) == 3); // free
  for (i = 1; i <= 5; i++) {
    berries[10][11] = i;
    assert(eye_ahead_kind(terrain, berries, 10, 10, 0) ==
           (uint8_t)(i == 5 ? 4 : i + 4));
  }
  berries[10][11] = 0;
  terrain[10][11] = 0;
  assert(eye_ahead_kind(terrain, berries, 10, 10, 2) == 2); // diagonal water corner
  terrain[10][11] = 1;
  // Nearby food can be found; directions are canonical compass axes.
  assert(!eye_food_bearing(terrain, berries, 10, 10));
  // Food underfoot is immediately reachable even though walking needs
  // no first leg. Nearby earlier-scanned fruit must not hide FOOD: HERE.
  berries[10][10] = 1;
  assert(eye_food_bearing(terrain, berries, 10, 10) == (uint8_t)(0x80 | 0x10));
  berries[9][10] = 1;
  assert(eye_food_bearing(terrain, berries, 10, 10) == (uint8_t)(0x80 | 0x10));
  berries[9][10] = berries[10][10] = 0;
  // The early underfoot check must not report submerged food as reachable.
  berries[10][10] = 1; terrain[10][10] = 0;
  assert(!eye_food_bearing(terrain, berries, 10, 10));
  terrain[10][10] = 1; berries[10][10] = 0;
  // Both corners use the same early underfoot result.
  berries[0][0] = berries[31][31] = 1;
  assert(eye_food_bearing(terrain, berries, 0, 0) == 0x90u);
  assert(eye_food_bearing(terrain, berries, 31, 31) == 0x90u);
  berries[0][0] = berries[31][31] = 0;
  berries[10][13] = 1;
  berries[8][9] = 1;
  bearing = eye_food_bearing(terrain, berries, 10, 10);
  assert(bearing == (uint8_t)(0x80 | 0x10 | 2 | 8)); // west, north
  // An obstructed diagonal must never be advertised as a valid step.
  terrain[9][10] = 0;   // north water, west still clear
  assert(eye_food_bearing(terrain, berries, 10, 10) ==
         (uint8_t)(0x80 | 0x10 | 2)); // steer west, not NW
  terrain[10][9] = 0;   // nearest NW food now unreachable at first step
  assert(eye_food_bearing(terrain, berries, 10, 10) ==
         (uint8_t)(0x80 | 0x10 | 1)); // use farther reachable eastern food
  berries[10][13] = 0;
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x40u);
  terrain[9][10] = 1;
  terrain[10][9] = 1;
  // A free diagonal landing is not enough: if both onward legs toward
  // the berry are water, show a safe cardinal approach instead.
  memset(berries, 0, sizeof berries);
  berries[12][12] = 1;
  terrain[11][12] = terrain[12][11] = 0;
  assert(eye_food_first_leg(terrain, 10, 10, 12, 12) == 1);
  assert(eye_food_bearing(terrain, berries, 10, 10) ==
         (uint8_t)(0x80 | 0x10 | 1));
  terrain[11][12] = terrain[12][11] = 1;
  assert(eye_food_first_leg(terrain, 10, 10, 12, 12) == (1 | 4));
  berries[12][12] = 0;
  // Farther than eight tiles is not shown as a close source.
  berries[8][9] = berries[10][13] = 0;
  berries[30][30] = 1;
  assert(!eye_food_bearing(terrain, berries, 10, 10));
  // A northward berry behind one blocked step needs a safe east
  // sidestep. From that sidestep, the HUD must NOT steer west again.
  memset(berries, 0, sizeof berries);
  berries[8][10] = 1;
  terrain[9][10] = 0;
  assert(eye_food_bearing(terrain, berries, 10, 10) == (uint8_t)(0x80 | 0x10 | 1));
  assert(eye_food_bearing(terrain, berries, 11, 10) == (uint8_t)(0x80 | 0x10 | 8));
  assert(eye_food_bearing(terrain, berries, 11, 9) == (uint8_t)(0x80 | 0x10 | 8));
  assert(eye_food_bearing(terrain, berries, 11, 8) == (uint8_t)(0x80 | 0x10 | 2));
  // Neither bypass has a legal second step: no invented bearing.
  terrain[9][11] = terrain[9][9] = 0;
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x40u);
  terrain[9][10] = terrain[9][11] = terrain[9][9] = 1;
  memset(berries, 0, sizeof berries);
  // A one-step berry is globally optimal. Preserve original row-order
  // tie breaking, including blocked neighboring berries and map edges.
  memset(berries, 0, sizeof berries);
  berries[9][10] = berries[10][9] = berries[10][11] = berries[11][10] = 1;
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x98u);
  terrain[9][10] = 0;
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x92u);
  terrain[10][9] = 3;
  terrain[11][9] = 2;  // A southern ramp makes the west cliff reachable.
  // West needs a detour; the directly accessible east berry wins.
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x91u);
  // With no directly reachable berry, still offer the original detour.
  berries[10][11] = berries[11][10] = 0;
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x94u);
  berries[10][11] = berries[11][10] = 1;
  terrain[11][9] = 0;
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x91u);
  terrain[10][11] = 0;
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x94u);
  terrain[9][10] = terrain[10][9] = terrain[10][11] = terrain[11][9] = 1;
  memset(berries, 0, sizeof berries);
  berries[0][1] = berries[1][0] = 1;
  assert(eye_food_bearing(terrain, berries, 0, 0) == 0x91u);
  memset(berries, 0, sizeof berries);
  berries[30][31] = berries[31][30] = 1;
  assert(eye_food_bearing(terrain, berries, 31, 31) == 0x98u);
  memset(berries, 0, sizeof berries);
  // Diagonal pickups are also a single legal move. Prefer one to
  // a closer-looking cardinal berry that requires a cliff detour.
  memset(berries, 0, sizeof berries);
  berries[10][9] = berries[11][11] = 1;
  terrain[10][9] = 3; terrain[9][9] = 2;  // northern ramp to the west cliff
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x95u);
  // An actual cardinal pickup retains priority.
  berries[10][11] = 1;
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x91u);
  berries[10][11] = 0;
  terrain[10][11] = 0;
  // East blocks the diagonal. The old west-cliff detour prefers north.
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x98u);
  terrain[9][9] = terrain[10][9] = terrain[10][11] = 1;
  memset(berries, 0, sizeof berries);
  berries[9][9] = berries[9][11] = berries[11][9] = berries[11][11] = 1;
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x9Au);
  terrain[9][10] = 0;
  assert(eye_food_bearing(terrain, berries, 10, 10) == 0x96u);
  terrain[9][10] = 1;
  memset(berries, 0, sizeof berries);
  berries[1][1] = 1; berries[30][30] = 1;
  assert(eye_food_bearing(terrain, berries, 0, 0) == 0x95u);
  assert(eye_food_bearing(terrain, berries, 31, 31) == 0x9Au);
  memset(berries, 0, sizeof berries);
  // Carriers preserve their team identity in the forward target HUD.
  memset(terrain,1,sizeof terrain); memset(berries,0,sizeof berries);
  berries[10][11]=9;
  assert(eye_ahead_kind(terrain, berries, 10, 10, 0)==9);
  berries[10][11]=10;
  assert(eye_ahead_kind(terrain, berries, 10, 10, 0)==10);
  terrain[10][11]=3;
  assert(eye_ahead_kind(terrain, berries, 10, 10, 0)==2);
  terrain[10][11]=1; berries[10][11]=0;
  // Proximity is encoded in otherwise unused compass bits. These are
  // approximate map distances, NOT a count of guaranteed walking steps.
  berries[10][14] = 1; // distance 4: NEAR
  assert(eye_food_bearing(terrain, berries, 10, 10) ==
         (uint8_t)(0x80 | 0x10 | 1));
  berries[10][14] = 0; berries[10][15] = 1; // 5: MID
  assert(eye_food_bearing(terrain, berries, 10, 10) ==
         (uint8_t)(0x80 | 1));
  berries[10][15] = 0; berries[10][18] = 1; // 8: MID
  assert(eye_food_bearing(terrain, berries, 10, 10) ==
         (uint8_t)(0x80 | 1));
  berries[10][18] = 0; berries[11][18] = 1; // 9: FAR
  assert(eye_food_bearing(terrain, berries, 10, 10) ==
         (uint8_t)(0x80 | 0x20 | 1 | 4));
  berries[11][18] = 0;
  // Reproduce every ANT EYE ray column term, including negative sines,
  // without crossing banks to the 16-bit SDCC multiply helper.
  for (int16_t s = -64; s <= 64; s += 8)
    for (int16_t c = -19; c <= 19; c += 2)
      assert(eye_mul_small((int8_t)s, (int8_t)c) == s * c);
  // Creature visuals should remain compact and centred on actual world
  // cells; unlike the old 128px-wide hitbox, grazing rays cannot paint
  // a multi-column checker wall. These checks do not change combat rules.
  assert(eye_entity_centered(128, 128));
  assert(eye_entity_centered(88, 88));
  assert(!eye_entity_centered(87, 128));
  assert(!eye_entity_centered(168, 128));
  assert(!eye_entity_centered(128, 87));
  assert(!eye_entity_centered(128, 168));
  assert(eye_entity_centered(384, 640)); // world subcell, not absolute tile
  // A whole body must not be duplicated in neighbouring ray columns.
  assert(!eye_entity_outer(128, 128));
  assert(!eye_entity_outer(112, 112));
  assert(!eye_entity_outer(143, 143));
  assert(eye_entity_outer(111, 128));
  assert(eye_entity_outer(144, 128));
  assert(eye_entity_outer(128, 111));
  assert(eye_entity_outer(128, 144));
  assert(eye_entity_height(40, 1) == 21);
  assert(eye_entity_height(15, 1) == 15);
  assert(eye_entity_height(40, 3) == 30);
  assert(eye_entity_height(10, 3) == 20);
  assert(eye_entity_height(40, 5) == 12);
  assert(eye_entity_height(10, 5) == 5);
  // Pheromone is visible only on nearby soil in the center of the world
  // cell. Water and high cliffs cannot generate false gold trail markers.
  assert(eye_show_scent(255, 1, 4, 1));
  assert(eye_show_scent(64, 2, 18, 1));
  assert(!eye_show_scent(63, 1, 4, 1));
  assert(!eye_show_scent(255, 0, 4, 1));
  assert(!eye_show_scent(255, 3, 4, 1));
  assert(!eye_show_scent(255, 1, 19, 1));
  assert(!eye_show_scent(255, 1, 4, 0));
  // World terrain must have stable material colors across x/y and
  // distance. No full grass-cell checkerboard: per-pixel renderer grain
  // already provides the natural surface texture at much finer scale.
  assert(eye_ground_class(0, 0, 0, 1) == 4);
  assert(eye_ground_class(1, 2, 3, 2) == 2);
  assert(eye_ground_class(1, 2, 2, 22) == 2);
  for (y = 0; y < 32; y++)
    for (x = 0; x < 32; x++) {
      assert(eye_ground_class(2, x, y, 1) == 1);
      assert(eye_ground_class(2, x, y, 24) == 1);
    }
  assert(eye_ground_class(3, 0, 0, 1) == 3);
  puts("GBC ANT EYE movement, targeting, food, scent visibility and terrain shading passed");
  test_food_scan_equivalence();
  return 0;
}
