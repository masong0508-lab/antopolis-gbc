#!/usr/bin/env python3
"""Actual GBC ROM walkthrough of the title MAP choice.

Taps SELECT on the title to reach THE SPIRAL, starts a game and checks the
live heights, nests and painted berries against tools/make_hand_maps.py.
Then saves, quits, continues from the title and checks that the moved red
nest comes back. Holding SELECT for START (sandbox) must not change the map.
Ordinary joypad input only; saves screenshots and a JSON report."""
import argparse, hashlib, json, re
from pathlib import Path
from gbc_queen_safety_smoke import Cartridge
import make_hand_maps as M

H = {'w': 0, 's': 1, 'g': 2, 'f': 2, 'Y': 2, 'R': 2, 'h': 3}


def sym(rom, name):
    m = re.search(r"([0-9A-Fa-f]{8})\s+_" + name + r"\b", rom.with_suffix(".map").read_text())
    assert m, name
    return int(m[1], 16)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", type=Path)
    ap.add_argument("--out", type=Path, default=Path("build/hand-maps"))
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    rep = {"rom_sha256": hashlib.sha256(a.rom.read_bytes()).hexdigest(), "checks": [], "passed": False}
    try:
        c = Cartridge(a.rom, False, False, a.out); mem = c.pyboy.memory
        hgt, nx, ny, gmap = sym(a.rom, "hgt"), sym(a.rom, "nestx"), sym(a.rom, "nesty"), sym(a.rom, "gmap")
        name, desc, rows = M.MAPS[4]
        assert name == "THE SPIRAL"
        def world_ok():
            return all(mem[hgt + y * 32 + x] == H[rows[y][x]] for y in range(32) for x in range(32))
        def nests():
            return (mem[nx], mem[ny], mem[nx + 1], mem[ny + 1])
        cells = ''.join(rows); yi, ri = cells.index('Y'), cells.index('R')
        want = (yi % 32, yi // 32, ri % 32, ri // 32)
        c.boot_title()
        assert "SEL MAP: RANDOM" in c.row(14), c.row(14)
        difficulty = c.row(7)
        def chord(direction):
            c.pyboy.button_press("select"); c.tick(4)
            c.press(direction, 5, 6)
            c.pyboy.button_release("select"); c.tick(8)
        chord("left")
        assert "POND HOP" in c.row(14), c.row(14)
        assert "HOP BETWEEN PONDS" in c.row(15), c.row(15)
        assert c.row(7) == difficulty
        chord("right")
        assert "RANDOM" in c.row(14), c.row(14)
        assert "A NEW WORLD" in c.row(15), c.row(15)
        assert c.row(7) == difficulty
        rep["checks"].append("SELECT plus left/right wraps both ways without changing difficulty or advancing on release")
        for _ in range(5): c.press("select", 3, 6)
        assert "SEL MAP: THE SPIRAL" in c.row(14), c.row(14)
        c.snapshot("01_title_spiral"); rep["checks"].append("SELECT taps walk the map list on the title")
        c.press("start", 3, 0)
        for _ in range(400):
            if mem[0xFF4A] == 128 or nests() == want: break
            c.tick(1)
        c.tick(240)
        assert nests() == want, nests()
        assert world_ok(), "live heights differ from THE SPIRAL"
        food = sym(a.rom, "food")
        painted = [(x, y) for y in range(32) for x in range(32) if rows[y][x] == 'f']
        kept = sum(mem[food + y * 32 + x] for x, y in painted)
        assert kept >= len(painted) - 2, (kept, len(painted))   # ants may already have picked one or two up
        assert mem[gmap] == 5
        c.snapshot("02_spiral_game"); rep["checks"].append("THE SPIRAL heights, nests and berries are live")
        c.tick(1200)
        c.press("start", 18, 40)
        c.press("a", 18, 30)
        if "AGAIN" in ''.join(c.row(r) for r in range(14, 18)): c.press("a", 18, 60)
        saved = c.battery()
        assert saved[64] == 0xB5, hex(saved[64])
        # Live disasters can change the authored heights before saving.
        # Compare the 2-bit terrain actually saved, not the pristine map.
        terrain = saved[64 + 18:64 + 18 + 256]
        saved_hgt = tuple((b >> shift) & 3 for b in terrain for shift in (0, 2, 4, 6))

        rep["checks"].append("save marks the hand-made map")
        c.press("b", 18, 40); c.press("b", 18, 350)
        assert "UP:CONTINUE" in c.row(10), c.row(10)
        for _ in range(2): c.press("select", 3, 6)           # title choice moves on; the save keeps its own map
        c.press("up", 3, 0)
        for _ in range(400):
            if mem[0xFF4A] == 128 and tuple(mem[hgt + i] for i in range(1024)) == saved_hgt:
                break
            c.tick(1)
        assert nests() == want and mem[gmap] == 5, (nests(), mem[gmap])
        assert tuple(mem[hgt + i] for i in range(1024)) == saved_hgt, "continue did not restore saved terrain"
        c.snapshot("03_continued"); rep["checks"].append("continue restores THE SPIRAL nests")
        c.tick(400)  # finish display setup before driving the pause menu
        c.press("start", 18, 40); c.press("b", 18, 40); c.press("b", 18, 350)
        c.press("select", 3, 6)                                # RANDOM -> THE MOAT
        before = c.row(14)
        assert "SEL MAP: THE MOAT" in before, before
        c.pyboy.button_press("select"); c.tick(10); c.pyboy.button_press("start"); c.tick(6)
        c.pyboy.button_release("start"); c.pyboy.button_release("select")
        for _ in range(400):
            if mem[0xFF4A] == 128: break
            c.tick(1)
        c.tick(240)
        assert mem[gmap] == 1, mem[gmap]
        moat = ''.join(M.MAPS[0][2]); assert nests() == (moat.index('Y') % 32, moat.index('Y') // 32, moat.index('R') % 32, moat.index('R') // 32)
        c.snapshot("04_sandbox")
        rep["checks"].append("holding SELECT for START keeps the shown map")
        rep["passed"] = True
    finally:
        (a.out / "report.json").write_text(json.dumps(rep, indent=2))
    print("GBC hand map smoke PASS:", "; ".join(rep["checks"]))


if __name__ == "__main__":
    main()
