#!/usr/bin/env python3
"""Scent affects the 3D scene but must not force unchanged header writes."""
import argparse
import hashlib
import json
from pathlib import Path

from gbc_eye_response_smoke import Trace, fixture
from gbc_pilot_safety_smoke import Cartridge


def measure(rom, out):
    cart=Cartridge(rom,"no-ray",out,make_fixture=fixture)
    try:
        assert cart.load_save()
        trace=Trace(cart,rom,"no-ray")
        before_header=[cart.row(0),cart.row(1)]
        before=cart.tile("ph",10,10)
        trace.press(["select"],12,240)
        assert before<255 and cart.tile("ph",10,10)==255
        assert [cart.row(0),cart.row(1)]==before_header
        assert len(trace.rays)==20, len(trace.rays)
        stable=len(trace.frames("eye_ui_ahead"))
        trace.press(["right"],3,150)
        trace.press(["right"],3,150)
        assert len(trace.frames("eye_ui_ahead"))>stable, "new heading never reached the HUD"
        assert cart.row(0)!=before_header[0]
        return {"stable_ahead_formats":stable,"heading_ahead_formats":len(trace.frames("eye_ui_ahead"))-stable,
                "unchanged_scent_header":before_header,"heading_header":[cart.row(0),cart.row(1)],
                "same_pose_and_turned_ray_columns":len(trace.rays)}
    finally:
        cart.pyboy.stop(save=False)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    stats=measure(a.rom.resolve(),a.out.resolve())
    assert stats["stable_ahead_formats"]==0, ("scent reformatted identical header",stats)
    r={"result":"PASS","rom_sha256":hashlib.sha256(a.rom.read_bytes()).hexdigest(),**stats}
    (a.out/"report.json").write_text(json.dumps(r,indent=2)+"\n");print(r)
