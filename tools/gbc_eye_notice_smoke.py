#!/usr/bin/env python3
"""Verify a live, stationary ANT.EYE notice returns to the navigation row."""
import argparse
import json
from pathlib import Path

from gbc_eye_response_smoke import Trace, viewport
from gbc_eye_response_smoke import fixture as response_fixture
from gbc_pilot_safety_smoke import Cartridge

def run(rom, out, case):
    out.mkdir(parents=True, exist_ok=True)
    cart = Cartridge(rom, case, out, make_fixture=response_fixture)
    try:
        assert cart.load_save()
        t = Trace(cart, rom, case)
        before = cart.row(14).strip()
        assert before.startswith(("HOME:", "DETOUR:", "FOOD:", "NO FOOD")), before
        position, opening = cart.cursor(), viewport(cart)
        t.press(["b"], 3, 8)
        label = cart.row(14).strip()
        assert label == "NO ENEMY IN REACH", ("the bite warning never appeared", label)
        t.clear()
        t.tick(60)
        assert cart.row(14).strip() == label, "the warning vanished too early"
        t.tick(140)
        restored = cart.row(14).strip()
        assert restored == before, ("stationary guide did not restore", before, restored)
        assert not t.frames("view_col") and not t.frames("eye_food_hint"), t.counts()
        assert cart.cursor() == position and viewport(cart) == opening, "guide refresh changed game or viewport"
        t.clear()
        t.press(["b"], 3, 8)
        t.tick(85)
        t.press(["b"], 3, 8)
        t.tick(45)
        assert cart.row(14).strip() == label, "repeated bite did not refresh notice duration"
        t.tick(145)
        assert cart.row(14).strip() == before
        t.press(["up"], 3, 8)
        assert cart.row(14).strip() == "BLOCKED: TURN FIRST"
        t.tick(120)
        t.press(["up"], 3, 8)
        t.tick(70)
        assert cart.row(14).strip() == "BLOCKED: TURN FIRST", "new blocked tap inherited old expiry"
        t.tick(130)
        assert cart.row(14).strip() == before
        t.press(["up"], 220, 4)
        assert cart.row(14).strip() == before, "blocked hold kept showing its notice after timeout"
        assert cart.cursor() == position
        return {"case": case, "initial_and_restored": before, "notice": label,
                "blocked_repress_restarts_timer_and_hold_expires": True,
                "rays_on_expiration": 0, "food_searches_on_expiration": 0, "duplicate_action_restarts_timer": True}
    finally:
        cart.pyboy.stop(save=False)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    results = [run(args.rom, args.out, case) for case in ("empty", "loaded")]
    (args.out / "notice.json").write_text(json.dumps({"result": "PASS", "cases": results}, indent=2) + "\n")
    print(results)
