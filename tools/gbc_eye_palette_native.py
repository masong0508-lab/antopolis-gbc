#!/usr/bin/env python3
"""Exercise the production SM83 palette scanner, not the host C fallback."""
import argparse
from pathlib import Path
import re
import subprocess

from pyboy import PyBoy

MAIN = r"""
uint8_t tiles[8];
volatile uint8_t status;
volatile uint16_t cases;
static uint8_t old_palette(void) {
    static const uint8_t old_flags[11] = {0,0,0,0,1,2,2,2,4,2,2};
    uint8_t k, m = 0;
    for (k=0;k<8;k++) m |= old_flags[tiles[k]];
    return m & 2u ? 2 : m & 4u ? 3 : m & 1u ? 1 : 0;
}
static uint16_t state = 0x6B19u;
static uint8_t random_class(void) {
    state ^= (uint16_t)(state << 7);
    state ^= (uint16_t)(state >> 9);
    state ^= (uint16_t)(state << 8);
    return (uint8_t)(state % 11u);
}
static void verify(void) {
    if (eye_tile_palette(tiles) != old_palette()) {
        status = 0xDE; for (;;) {}
    }
    ++cases;
}
void main(void) {
    uint8_t i,j,k,a,b,type;
    static const uint8_t backgrounds[4] = {0,3,4,8};
    uint16_t n;
    disable_interrupts();
    for (type=0;type<4;type++) for (i=0;i<8;i++) for (j=i+1;j<8;j++)
        for (a=0;a<11;a++) for (b=0;b<11;b++) {
            for (k=0;k<8;k++) tiles[k] = backgrounds[type];
            tiles[i] = a; tiles[j] = b;
            verify();
        }
    for (n=0;n<4096;n++) {
        for (k=0;k<8;k++) tiles[k] = random_class();
        verify();
    }
    status = 0xAC; for (;;) {}
}
"""

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("source","compiler","out"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    src=a.source.read_text()
    fun=re.search(r"static uint8_t eye_tile_palette\([^)]*\) __sdcccall\(1\) __naked \{.*?\n\}",src,re.S)
    assert fun, "native palette scanner missing"
    unit,rom=a.out/"palette.c",a.out/"palette.gbc"
    unit.write_text("#include <gb/gb.h>\n#include <stdint.h>\n"+fun[0]+MAIN)
    subprocess.run([a.compiler,"-Wf--opt-code-size","-Wl-j","-Wm-yc","-o",rom,unit],check=True)
    syms={k:int(v,16) for k,v in re.findall(r"^DEF (_status|_cases) (0x[0-9A-Fa-f]+)",
          rom.with_suffix(".noi").read_text(),re.M)}
    assert len(syms)==2
    gb=PyBoy(str(rom),window="null",cgb=True,sound_volume=0)
    gb.set_emulation_speed(0)
    try:
        for _ in range(120):
            gb.tick(100,False,False)
            if gb.memory[syms["_status"]] in (0xAC,0xDE): break
        addr=syms["_cases"]
        count=gb.memory[addr] | (gb.memory[addr+1]<<8)
        assert gb.memory[syms["_status"]]==0xAC and count==4*28*121+4096, count
        print(f"{count:,} actual SM83 palette rows match BIP19 priority exactly")
    finally:
        gb.stop(save=False)

if __name__=="__main__":
    main()
