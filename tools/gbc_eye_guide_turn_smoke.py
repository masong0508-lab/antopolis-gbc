#!/usr/bin/env python3
"""A camera-only turn must not rebuild the stationary ANT EYE guide."""
import argparse
import hashlib
import json
from pathlib import Path

from gbc_eye_response_smoke import Trace, fixture, viewport
from gbc_pilot_safety_smoke import Cartridge

def run(rom, out, case):
    cart = Cartridge(rom, case, out, make_fixture=fixture)
    try:
        assert cart.load_save()
        trace = Trace(cart, rom, case)
        guide = cart.row(14)
        calls = []
        addr = trace.symbols["_eye_ui_guide"]
        cart.pyboy.hook_register(addr >> 16, addr & 65535, lambda _: calls.append(trace.frame), None)
        trace.press(["right"], 3, 130)
        assert trace.rays and len(trace.rays) == 20 and cart.row(14) == guide
        stable = len(calls)
        matched = [hashlib.sha256(part).hexdigest() for part in viewport(cart)]
        # This ready worker has no reachable enemy on the second bearing.
        # A missed action replaces the guide temporarily. A camera turn
        # dismisses the notice, and the same guide must then be restored.
        trace.press(["b"], 3, 35)
        assert cart.row(14).strip() == "NO ENEMY IN REACH", cart.row(14)
        before_restore = len(calls)
        trace.press(["left"], 3, 130)
        assert cart.row(14) == guide
        return dict(case=case, stable_guide_formats=stable,
                    notice_dismissal_formats=len(calls)-before_restore,
                    guide=guide, match_after_turn=matched)
    finally:
        cart.pyboy.stop(save=False)

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path); p.add_argument("--out",type=Path,required=True)
    a=p.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
    routes=[run(a.rom.resolve(),a.out.resolve(),case) for case in ("empty","loaded")]
    report=dict(rom_sha256=hashlib.sha256(a.rom.read_bytes()).hexdigest(),routes=routes)
    (a.out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)
    assert all(r["stable_guide_formats"]==0 and r["notice_dismissal_formats"]==1 for r in routes),routes
