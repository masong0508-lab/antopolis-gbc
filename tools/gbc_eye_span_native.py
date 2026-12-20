#!/usr/bin/env python3
"""Validate the actual SDCC span writer on emulated CGB, across all clipped spans."""
import argparse
import json
from pathlib import Path
import re
import subprocess

from pyboy import PyBoy

SUPPORT = r"""
#include <gb/gb.h>
#include <stdint.h>
uint8_t cls[98];
volatile uint8_t result, progress;
volatile uint16_t measured[7];
"""
RUN = r"""
void main(void) {
  uint8_t a, b, k, color;
  static const uint8_t sizes[7] = {1, 4, 8, 16, 32, 64, 96};
  disable_interrupts();
  for (a = 0; a <= 96; ++a) {
    for (b = a; b <= 96; ++b) {
      color = (uint8_t)((a + b) % 11);
      for (k = 0; k < 98; ++k) cls[k] = 0xA5;
      eye_fill_span(a, b, color);
      for (k = 0; k < 98; ++k) {
        if (cls[k] != (k >= a && k < b ? color : 0xA5)) {
          result = 0xDE; for (;;) {}
        }
      }
    }
    progress = a;
  }
  for (k = 0; k < 7; k++) {
    TAC_REG = 0; DIV_REG = 0; TIMA_REG = 0;
    TAC_REG = 5; /* one tick per 16 CPU cycles, ample range for these spans */
    eye_fill_span(0, sizes[k], 4);
    TAC_REG = 0;
    measured[k] = TIMA_REG;
  }
  result = 0xAC;
  for (;;) {}
}
"""

def measure(source, compiler, out):
    out.mkdir(parents=True, exist_ok=True)
    s=source.read_text()
    span=re.search(r"static void eye_fill_span\([^)]*\)[^{]*\{.*?\n\}",s,re.S)
    assert span
    unit, rom=out/"probe.c",out/"probe.gbc"
    unit.write_text(SUPPORT+span[0]+RUN)
    subprocess.run([compiler,"-Wf--opt-code-size","-Wl-m","-Wl-j","-Wm-yc","-o",rom,unit],check=True)
    syms=dict((name,int(addr,16)) for name,addr in
        re.findall(r"^DEF (_result|_progress|_measured) (0x[0-9A-Fa-f]+)",rom.with_suffix(".noi").read_text(),re.M))
    assert len(syms)==3, syms
    gb=PyBoy(str(rom),window="null",cgb=True,sound_volume=0)
    gb.set_emulation_speed(0)
    try:
        for _ in range(250):
            gb.tick(100,False,False)
            if gb.memory[syms["_result"]] in (0xAC,0xDE): break
        status=gb.memory[syms["_result"]]
        assert status==0xAC and gb.memory[syms["_progress"]]==96,(status,gb.memory[syms["_progress"]])
        return [gb.memory[syms["_measured"]+2*i] * 16 for i in range(7)]
    finally:
        gb.stop(save=False)

def main():
    p=argparse.ArgumentParser()
    for field in ("reference","candidate","compiler","out"):
        p.add_argument(field,type=Path)
    a=p.parse_args()
    old=measure(a.reference.resolve(),a.compiler.resolve(),a.out.resolve()/"baseline")
    new=measure(a.candidate.resolve(),a.compiler.resolve(),a.out.resolve()/"candidate")
    info={"lengths":[1,4,8,16,32,64,96],"BIP18_rounded_guest_cycles":old,
          "BIP19_rounded_guest_cycles":new,"span_cases_per_rom":4753}
    print(json.dumps(info,indent=2))
    assert new[-1] < old[-1] and new[-2] < old[-2], info

if __name__=="__main__":
    main()
