#!/usr/bin/env python3
"""Matched real map-loop execution and OAM output on a quiet small colony."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import statistics

from gbc_queen_safety_smoke import Cartridge, battery_fixture, checksum

def sample(rom, workers):
    from pyboy import PyBoy
    data=bytearray(battery_fixture(False,False).getvalue())
    data[466:616]=bytes(150)
    # A dry nest on either side; stationary workers on protected islands.
    heights=[0]*1024
    heights[26*32+4]=heights[5*32+27]=heights[24*32+4]=heights[26*32+8]=1
    data[73:75]=bytes((4,24))
    data[82:338]=bytes(sum(heights[i+j]<<(2*j) for j in range(4)) for i in range(0,1024,4))
    for i in range(workers):
        x,y=(4,26) if i%2==0 else (8,26)
        data[466+i*3:469+i*3]=bytes((x,y,1 if i%2==0 else 3))
    data[616]=checksum(data[64:616])
    c=Cartridge.__new__(Cartridge)
    c.pyboy=PyBoy(str(rom),ram_file=io.BytesIO(data),window="null",cgb=True,sound_volume=0)
    c.pyboy.set_emulation_speed(0)
    try:
        c.boot_title()
        c.press("up",3,0)
        c.tick(130)
        assert c.pyboy.memory[0xFF4A]==128, "Continue did not restore map"
        def symbol(name):
            import re
            s=rom.with_suffix(".noi").read_text()
            return int(re.search(r"^DEF _"+name+r" (0x[0-9A-Fa-f]+)$",s,re.M)[1],16)
        start=symbol("vsync")
        end=start+15
        assert rom.read_bytes()[end]==0xC9, "unexpected GBDK vsync implementation"
        seen, ticks = [], []
        phase=None
        def after_vsync(_):
            nonlocal phase
            phase=c.pyboy._cycles()
        def next_vsync(_):
            if phase is None: return
            ticks.append(c.pyboy._cycles()-phase)
            seen.append(bytes(c.pyboy.memory[0xC000:0xC0A0]))
        c.pyboy.hook_register(0,end,after_vsync,None)
        c.pyboy.hook_register(0,start,next_vsync,None)
        for _ in range(28):
            if len(ticks)>=44: break
            c.tick(12)
        # Ignore startup and the final partial sample. OAM is sampled from
        # native shadow bytes immediately after each complete iteration.
        assert len(ticks)>40, (workers,len(ticks))
        return {"cycles":ticks[8:40],"oam":[s.hex() for s in seen[8:40]],
                "visible": [sum(ys[i*4]!=0 for i in range(4,40)) for ys in seen[8:40]]}
    finally:
        c.pyboy.stop(save=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("baseline","candidate","out"):p.add_argument(k,type=Path)
    a=p.parse_args()
    r={"result":"PASS","cases":[]}
    for workers in (0,6,36):
        old,new=(sample(x.resolve(), workers) for x in (a.baseline,a.candidate))
        # Tile/attr bytes of invisible sprite slots can carry unrelated
        # retained animation values. Visible bytes plus every position
        # must match exactly, independent of that invisible history.
        def normalize(items):
            return [b"".join(v if v[0]!=0 else v[:2] for v in
                [bytes.fromhex(s)[i:i+4] for i in range(0,160,4)]) for s in items]
        assert normalize(old["oam"])==normalize(new["oam"]), workers
        b,n=(statistics.median(x["cycles"]) for x in (old,new))
        if max(new["visible"]) < 36:
            assert n<b, ("native map loop did not get cheaper", workers,b,n)
        r["cases"].append({"initial_workers":workers,"on_screen":new["visible"],
                           "baseline_cycles":old["cycles"],"candidate_cycles":new["cycles"],
                           "median_guest_cycles":[b,n],"map_oam_exact":True})
    r["rom_sha256"]=hashlib.sha256(a.candidate.read_bytes()).hexdigest()
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/"report.json").write_text(json.dumps(r,indent=2)+"\n")
    print(r)
