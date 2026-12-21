#!/usr/bin/env python3
"""Count the blocked-step audio routine on real held/repressed input."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from gbc_eye_response_smoke import Trace, fixture, viewport
from gbc_pilot_safety_smoke import Cartridge


def run(rom,out):
    out.mkdir(parents=True,exist_ok=True)
    cart=Cartridge(rom,"no-ray",out,make_fixture=fixture)
    try:
        assert cart.load_save()
        t=Trace(cart,rom,"no-ray")
        data=rom.read_bytes()[:0x8000]
        # The static sfx_deny wrapper loads envelope 0x81, C4=0x060c,
        # and zero sweep before calling channel 1. It has no public symbol.
        matches=list(re.finditer(rb"\x3e\x81\xf5\x33\x11\x0c\x06\xaf\xcd..\xc9",data,re.S))
        assert len(matches)==1, "expected the unique native denial routine"
        addr=matches[0].start()
        calls=[]
        cart.pyboy.hook_register(int(addr>=0x4000),addr,lambda _:calls.append(t.frame),None)
        before=viewport(cart)
        pose=cart.cursor()
        t.press(["up"],96,4)
        hold=list(calls)
        assert cart.cursor()==pose and not t.rays and viewport(cart)==before
        assert cart.row(14).strip()=="BLOCKED: TURN FIRST", cart.row(14)
        t.press(["up"],3,10)
        repressed=list(calls[len(hold):])
        assert len(repressed)==1 and cart.cursor()==pose
        t.tick(210)
        assert "BLOCKED" not in cart.row(14)
        return {"held_calls":hold,"repress_calls":repressed,"viewport_unchanged":True,
                "stationary_cursor":pose,"guide_restored":True,"ray_columns":len(t.rays)}
    finally:
        cart.pyboy.stop(save=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args(); r=run(a.rom.resolve(),a.out.resolve())
    assert len(r["held_calls"])==1, ("held direction retriggered the denial sound",r)
    r.update(result="PASS",rom_sha256=hashlib.sha256(a.rom.read_bytes()).hexdigest())
    (a.out/"blocked-audio.json").write_text(json.dumps(r,indent=2)+"\n");print(r)
