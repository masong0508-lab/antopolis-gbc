#!/usr/bin/env python3
"""Verify both real Same GB turn cards, then measure tile-map uploads."""
import argparse
from pathlib import Path

from gbc_hand_map_smoke import sym
from gbc_orders_smoke import fn_addr
from gbc_queen_safety_smoke import Cartridge


def run(rom, out, modern):
    c = Cartridge(rom, False, False, out)
    m = c.pyboy.memory
    qhp, stock, mana, hgt, food = (sym(rom, x) for x in ("qhp", "stock", "mana", "hgt", "food"))
    original = c.battery()[64:617]
    counter = 0
    measured = []
    try:
        c.boot_title()
        for _ in range(6):
            c.press("select", 4, 9)
        c.press("down", 4, 30)
        c.press("start", 5, 500)
        assert m[0xFF4A] == 128
        def count(_):
            nonlocal counter
            counter += 1
        addr = fn_addr(rom, "set_win_tiles")
        c.pyboy.hook_register(int(addr >= 0x4000), addr, count, None)
        for side, header in ((1, "P2 RED: YOUR TURN"), (0, "P1 BLACK: YOUR TURN")):
            counter = 0
            for _ in range(32):
                if m[0xFF4A] == 0 and header in c.row(6):
                    break
                c.tick(100)
            assert c.row(6).rstrip() == header, c.row(6)
            assert "PASS THE GB" in c.row(8)
            assert "PRESS START" in c.row(10)
            frozen = bytes(m[hgt:hgt + 1024]), bytes(m[food:food + 1024])
            if modern:
                assert c.row(4).rstrip() == "MAP: POND HOP", c.row(4)
                assert c.row(5).rstrip() == "LINK THE ISLANDS", c.row(5)
                assert c.row(11).rstrip() == f"QUEENS YOU {m[qhp + side]} FOE {m[qhp + (side ^ 1)]}", c.row(11)
                assert int(c.row(12)[5:7]) == m[mana], c.row(12)
                assert int(c.row(12)[13:15]) == m[stock + side], c.row(12)
                assert "HOLD SEL UP: HOME" in c.row(14), c.row(14)
                c.snapshot(f"pass-{'red' if side else 'black'}")
            c.press("a", 12, 30)  # refuse non-START input
            c.tick(180)           # guarantee transfer waiting does not tick the world
            assert m[0xFF4A] == 0 and header in c.row(6), c.row(6)
            assert frozen == (bytes(m[hgt:hgt + 1024]), bytes(m[food:food + 1024]))
            c.press("start", 12, 0)
            if modern:
                for _ in range(40):
                    c.tick(1)
                    if m[0xFF4A] == 128:
                        break
                assert c.row(1).startswith("Q") and c.row(1)[14] == "T", c.row(1)
                assert int(c.row(1)[15:17]) in (29, 30), c.row(1)
            c.tick(36)
            assert m[0xFF4A] == 128 and "MANA" in c.row(0) and "FOOD" in c.row(0)
            measured.append(counter)
        assert c.battery()[64:617] == original
    finally:
        c.pyboy.stop(save=False)
    return measured


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", type=Path)
    ap.add_argument("--baseline", type=Path)
    ap.add_argument("--out", type=Path, default=Path("build/handoff"))
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    current = run(a.rom, a.out, True)
    assert current == [37, 37], current
    if a.baseline:
        previous = run(a.baseline, a.out, False)
        assert previous == [72, 72], previous
        print("Window tile-map uploads per real handoff:", previous, "→", current)
    print("GBC handoff PASS: both roles, exact live stats, no action while passing, HUD return and preserved solo save.")


if __name__ == "__main__":
    main()
