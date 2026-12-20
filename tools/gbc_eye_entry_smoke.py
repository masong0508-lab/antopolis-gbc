#!/usr/bin/env python3
"""Measure ANT EYE entry VRAM traffic and verify the first complete screen."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from gbc_eye_response_smoke import fixture, Trace, viewport
from gbc_pilot_safety_smoke import Cartridge


def capture(rom, out, case):
    cart = Cartridge(rom, "entry", out, make_fixture=lambda _: fixture(case))
    bus = cart.pyboy.memory
    trace = Trace(cart, rom, "empty")
    entry = []

    def sampler():
        if not entry and cart.eye_event():
            entry.append(trace.frame)

    # Route through Continue and the actual SELECT+START chord. Preserve the
    # same wait/release sequence as the broader pilot safety tests.
    def ticking(frames):
        for _ in range(frames):
            trace.frame += 1
            cart.pyboy.tick(1, True, False)
            sampler()

    cart.tick = ticking
    try:
        assert cart.load_save()
        assert len(entry) == 1 and len(trace.rays) == 20
        addr = [0x9c00 + y * 32 + x for y in (0,1,14,15,16,17) for x in range(20)]
        report = {}
        for bank, name in enumerate(("tilemap", "palette")):
            bus[0xff4f] = bank
            report[name] = list(bus[a] for a in addr)
        bus[0xff4f] = 0
        report["hud"] = [cart.row(r) for r in (0,1,14,15,16,17)]
        report["viewport"] = [hashlib.sha256(x).hexdigest() for x in viewport(cart)]
        first_ray = next(i for i, (_, n, _) in enumerate(trace.events) if n == "view_col")
        report["panel_calls"] = dict(Counter(n for f, n, _ in trace.events[:first_ray]
                                   if f >= entry[0] and n in ("set_win_tile_xy", "set_win_tiles")))
        report["setup_frames"] = trace.frames("view_col")[0] - entry[0]
        report["sweep_frames"] = trace.frames("view_col")[-1] - trace.frames("view_col")[0]
        cart.snapshot("first-complete-view")
        return report
    finally:
        cart.pyboy.stop(save=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--fixture", choices=("scene", "food", "home"), default="scene")
    p.add_argument("--baseline", type=Path)
    p.add_argument("--record-untuned", action="store_true")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    report = capture(a.rom, a.out, a.fixture)
    (a.out / "entry.json").write_text(json.dumps(report, indent=2) + "\n")
    print({k: report[k] for k in ("hud", "panel_calls", "setup_frames", "sweep_frames")})
    if not a.record_untuned:
        assert report["panel_calls"].get("set_win_tile_xy", 0) <= 46
        assert report["panel_calls"]["set_win_tiles"] == 3
        assert report["hud"][0].startswith("ANT EYE ANT")
        assert report["hud"][3:] == ["UP/DN WALK L/R TURN ", "A NEXT ANT  B BITE  ", "SEL SCENT  START MAP"]
    if a.baseline:
        old = json.loads(a.baseline.read_text())
        for key in ("tilemap", "palette", "viewport"):
            assert report[key] == old[key], key
        assert report["setup_frames"] <= old["setup_frames"], "entry slowed"
