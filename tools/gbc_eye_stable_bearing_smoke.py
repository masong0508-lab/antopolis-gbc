#!/usr/bin/env python3
"""Turn the rays without rewriting an unchanged target or heading."""
import argparse
import hashlib
import json
from pathlib import Path
from gbc_eye_response_smoke import Trace,fixture,viewport
from gbc_pilot_safety_smoke import Cartridge


def run(rom,out):
    out.mkdir(parents=True,exist_ok=True)
    cart=Cartridge(rom,"switch",out,make_fixture=fixture)
    try:
        assert cart.load_save()
        tr=Trace(cart,rom,"switch")
        address=tr.symbols["_set_win_tile_xy"]
        bank=address>>16 or int(address>=0x4000)
        positions=[]
        def wrote(_):
            rf=cart.pyboy.register_file
            positions.append((rf.A,rf.E))
        cart.pyboy.hook_deregister(bank,address&65535)
        cart.pyboy.hook_register(bank,address&65535,wrote,None)
        ahead=cart.row(1)
        bearing=cart.row(0)[18:20]
        before=cart.pyboy.memory[tr.symbols["_vang"]]
        tr.press(["right"],3,180)
        turn_angle=cart.pyboy.memory[tr.symbols["_vang"]]
        assert turn_angle==(before+1)&15 and len(tr.rays)==20
        assert cart.row(1)==ahead,(ahead,cart.row(1))
        stationary=[t for t in positions if t[1]==1]
        same_bearing=[t for t in positions if t[1]==0 and t[0]>=18]
        assert cart.row(0)[18:20]==bearing
        turn_one=tuple(hashlib.sha256(x).hexdigest() for x in viewport(cart))
        positions.clear()
        tr.press(["right"],3,180)
        after=cart.row(1)
        assert ahead!=after, (ahead,after)
        target_changed=[t for t in positions if t[1]==1]
        assert len(target_changed)==20
        changed_bearing=[t for t in positions if t[1]==0 and t[0]>=18]
        assert len(changed_bearing)==2 and cart.row(0)[18:20]!=bearing
        return {"unchanged_target":ahead,"new_target":after,"same_target_writes":len(stationary),
                "different_target_writes":len(target_changed),"same_bearing_writes":len(same_bearing),"changed_bearing_writes":len(changed_bearing),"turned_rays":len(tr.rays),
                "lcd_one_turn":turn_one,"lcd_two_turns":tuple(hashlib.sha256(x).hexdigest() for x in viewport(cart))}
    finally:
        cart.pyboy.stop(save=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args(); r=run(a.rom.resolve(),a.out.resolve())
    assert r["same_target_writes"]==0, ("same target wrote its whole AHEAD row",r)
    r.update(rom_sha256=hashlib.sha256(a.rom.read_bytes()).hexdigest())
    (a.out/"report.json").write_text(json.dumps(r,indent=2)+"\n");print(r)
    assert r["same_bearing_writes"]==0, ("same bearing wrote two tiles",r)
