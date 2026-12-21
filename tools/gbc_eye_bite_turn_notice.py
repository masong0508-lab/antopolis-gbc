#!/usr/bin/env python3
"""Prove compound turn+bite retains actual successful bite feedback."""
import argparse
import hashlib
import json
from pathlib import Path
from gbc_eye_response_smoke import Trace, fixture, viewport
from gbc_pilot_safety_smoke import Cartridge

def run(rom,out):
    out.mkdir(parents=True,exist_ok=True)
    cart=Cartridge(rom,"bite",out,make_fixture=fixture)
    try:
        assert cart.load_save()
        t=Trace(cart,rom,"bite")
        before=cart.cursor()
        assert cart.workers()[1]["alive"] and "ENEMY BITE" in cart.row(1)
        first=cart.pyboy.memory[t.symbols["_vang"]]
        t.press(["b","right"],3,110)
        assert not cart.workers()[1]["alive"],"compound input did not bite"
        assert cart.pyboy.memory[t.symbols["_vang"]]==(first+1)&15,"compound input did not turn"
        assert cart.cursor()==before and len(t.rays)==20
        notice=cart.row(14).strip()
        lcd=tuple(hashlib.sha256(v).hexdigest() for v in viewport(cart))
        t.tick(200)
        guide=cart.row(14).strip()
        assert notice!=guide or notice!="ENEMY ANT DEFEATED"
        return {"cursor":before,"facing_before":first,"facing_after":(first+1)&15,
                "notice":notice,"guide":guide,"rays":len(t.rays),"viewport_sha256":lcd}
    finally:
        cart.pyboy.stop(save=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();r=run(a.rom.resolve(),a.out.resolve())
    assert r["notice"]=="ENEMY ANT DEFEATED",("turn erased successful bite feedback",r)
    assert "ENEMY ANT DEFEATED"!=r["guide"],r
    r.update(result="PASS",rom_sha256=hashlib.sha256(a.rom.read_bytes()).hexdigest())
    (a.out/"bite-turn.json").write_text(json.dumps(r,indent=2)+"\n");print(r)
