#!/usr/bin/env python3
"""Play a bite plus real forward/backward movement on the same sample."""
import argparse
import hashlib
import json
from pathlib import Path
from gbc_eye_response_smoke import Trace, fixture, viewport
from gbc_pilot_safety_smoke import Cartridge, fixture as pilot_fixture

def run(rom,out,direction):
    out.mkdir(parents=True,exist_ok=True)
    cart=Cartridge(rom,"bite",out,make_fixture=fixture)
    try:
        assert cart.load_save()
        t=Trace(cart,rom,"bite")
        assert cart.cursor()==[10,10] and cart.workers()[1]["alive"] and "ENEMY BITE" in cart.row(1)
        t.press(["b",direction],3,110)
        assert not cart.workers()[1]["alive"],"compound input did not kill adjacent enemy"
        end=cart.cursor()
        assert end==([11,10] if direction=="up" else [10,10]),(direction,end)
        assert len(t.rays)==20
        info=cart.row(14).strip()
        lcd=tuple(hashlib.sha256(v).hexdigest() for v in viewport(cart))
        t.tick(200)
        guide=cart.row(14).strip()
        return {"input":direction,"cursor":end,"notice":info,"guide":guide,"rays":len(t.rays),"viewport_sha256":lcd}
    finally:
        cart.pyboy.stop(save=False)

def switch_walk(rom,out):
    out.mkdir(parents=True,exist_ok=True)
    cart=Cartridge(rom,"switch-forward",out,make_fixture=pilot_fixture)
    try:
        assert cart.load_save()
        assert "ANT 1" in cart.row(0)
        t=Trace(cart,rom,"switch")
        t.press(["a","up"],3,110)
        assert cart.cursor()==[23,22] and cart.workers()[1]["carry"]==1
        return {"header":cart.row(0).strip(),"cursor":cart.cursor(),"carried":True}
    finally:
        cart.pyboy.stop(save=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();r=[run(a.rom.resolve(),a.out.resolve(),k) for k in ("up","down")]
    assert all(x["notice"]=="ENEMY ANT DEFEATED" and x["guide"]!="ENEMY ANT DEFEATED" for x in r),("walking erased bite feedback",r)
    switch=switch_walk(a.rom.resolve(),a.out.resolve())
    assert "ANT 2" in switch["header"],("switch+walk kept the old pilot label",switch)
    data={"result":"PASS","rom_sha256":hashlib.sha256(a.rom.read_bytes()).hexdigest(),"cases":r,"switch_walk":switch}
    (a.out/"bite-walk.json").write_text(json.dumps(data,indent=2)+"\n");print(data)
