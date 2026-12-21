#!/usr/bin/env python3
"""Verify BIP16 still meets the shared GBC workflow's bank limits."""
import argparse
import json
from pathlib import Path
import re
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("rom",type=Path)
a=p.parse_args()
rom=a.rom.read_bytes()
t=a.rom.with_suffix(".map").read_text()
areas={n:(int(s,16),int(b,16)) for n,s,b in
       re.findall(r"^(_[A-Z0-9_]+)\s+([0-9A-F]{8})\s+([0-9A-F]{8})\s+=",t,re.M)}
hs,hn=areas["_HOME"]
cs,cn=areas["_CODE"]
assert len(rom)==0x10000 and rom[0x147:0x149]==b"\x1b\x01"
assert 0x200 <= hs and cs >= hs+hn+128 and cs+cn <= 0x8000
assert areas["_CODE_3"][1] < 0x4000
assert areas["_DATA"][1]+areas["_INITIALIZED"][1]<=6000
print(json.dumps({"home_start":hex(hs),"home_end":hex(hs+hn),"home_reserve":cs-hs-hn,
      "code_start":hex(cs),"fixed_free":0x8000-cs-cn,"bank3_free":0x4000-areas["_CODE_3"][1],
      "static_ram":areas["_DATA"][1]+areas["_INITIALIZED"][1],"rom_bytes":len(rom)},indent=2))
