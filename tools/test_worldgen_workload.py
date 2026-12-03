#!/usr/bin/env python3
"""Compile shipping world-generation code against its frozen previous
implementation. Compare exact output and count actual cell visits.
Counters exist only in this host fixture, never in the cartridge."""
from pathlib import Path
import os, re, shlex, subprocess, tempfile
root = Path(__file__).resolve().parents[1]
source = (root / "src/terrain_build.c").read_text()
match = re.search(r"void terrain_smooth\([\s\S]*?\n\}", source)
assert match, "shipping function missing"
actual = match.group()
assert actual.count("for(x=0;x<TERRAIN_SIZE;x++) {") == 1
actual = actual.replace("for(x=0;x<TERRAIN_SIZE;x++) {", "for(x=0;x<TERRAIN_SIZE;x++) { ++visits;")

preamble = r"""
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
#define FOOD_PATCH_LIMIT 16u
#define TERRAIN_SIZE 32
#define BANKED
static unsigned long visits;
static uint32_t seed=0x23ef568a;
static uint32_t rng(void){ seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed; }
"""
reference = r"""
void previous(uint8_t heights[TERRAIN_SIZE][TERRAIN_SIZE]) BANKED {
  uint8_t pass,x,y,a,b;
  for(pass=0;pass<3;pass++)
    for(y=0;y<TERRAIN_SIZE;y++)
      for(x=0;x<TERRAIN_SIZE;x++) {
        a=heights[y][x];
        if(!a) continue;
        if(x+1<TERRAIN_SIZE) {
          b=heights[y][x+1];
          if(b) {
            if(a>b+1) heights[y][x]=b+1;
            else if(b>a+1) heights[y][x+1]=a+1;
          }
        }
        a=heights[y][x];
        if(y+1<TERRAIN_SIZE) {
          b=heights[y+1][x];
          if(b) {
            if(a>b+1) heights[y][x]=b+1;
            else if(b>a+1) heights[y+1][x]=a+1;
          }
        }
      }
}
"""
cases = r"""
int main(void){static uint8_t a[32][32],b[32][32];unsigned n=0;
 for(unsigned k=0;k<4096;k++){
  memset(a,0,sizeof a);
  if(k<256){a[0][0]=k&3;a[0][1]=(k>>2)&3;a[1][0]=(k>>4)&3;a[1][1]=(k>>6)&3;}
  else for(unsigned y=0;y<32;y++)for(unsigned x=0;x<32;x++)a[y][x]=(uint8_t)(rng()&3);
  memcpy(b,a,sizeof a);previous(a);visits=0;terrain_smooth(b);assert(!memcmp(a,b,sizeof a));++n;
 }
 memset(b,1,sizeof b);b[15][15]=3;visits=0;terrain_smooth(b);printf("GBC terrain cell visits: %lu\n",visits);assert(visits==1024);
 printf("GBC byte-identical terrain: %u maps\n",n);return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    source_file = Path(tmp) / "worldgen.c"
    exe = Path(tmp) / "worldgen"
    source_file.write_text(preamble + reference + actual + "\n" + cases)
    subprocess.run(shlex.split(os.environ.get("HOSTCC", "cc")) +
                   ["-std=c99", "-Wall", "-Wextra", "-Werror", "-pedantic", "-O2",
                    str(source_file), "-o", str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
