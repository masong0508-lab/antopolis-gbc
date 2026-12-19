#!/usr/bin/env python3
"""GBC keypad tests: pick a map in Versus, recover from no cable, and play it."""
import argparse
from pathlib import Path

from gbc_hand_map_smoke import H, sym
from gbc_queen_safety_smoke import Cartridge
import make_hand_maps as maps


def chord(c, direction):
    c.pyboy.button_press("select")
    c.tick(4)
    c.press(direction, 5, 6)
    c.pyboy.button_release("select")
    c.tick(8)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", type=Path)
    ap.add_argument("--out", type=Path, default=Path("build/versus-map"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    c = Cartridge(args.rom, False, False, args.out)
    mem = c.pyboy.memory
    try:
        c.boot_title()
        c.press("right", 4, 6)
        assert "HARD" in c.row(7), c.row(7)
        c.press("down", 3, 20)
        assert c.row(0).startswith("2 PLAYERS"), c.row(0)
        assert "SAME GB" in c.row(5), c.row(5)
        assert "SEL MAP: RANDOM" in c.row(13), c.row(13)
        assert "HARD" in c.row(10), c.row(10)
        chord(c, "left")
        assert "POND HOP" in c.row(13), c.row(13)
        assert "HOP BETWEEN PONDS" in c.row(14), c.row(14)
        chord(c, "right")
        assert "RANDOM" in c.row(13), c.row(13)
        for name in ("THE MOAT", "TWIN ISLES", "THE MAZE", "HOURGLASS", "THE SPIRAL"):
            c.press("select", 4, 8)
            assert name in c.row(13), c.row(13)
        c.press("right", 4, 8)
        assert "LINK CABLE" in c.row(5)
        assert "HOST SETS MAP" in c.row(8), c.row(8)
        c.press("start", 4, 230)
        assert "NO LINK" in c.row(12), c.row(12)
        assert "THE SPIRAL" in c.row(13), c.row(13)
        assert "HARD" in c.row(10), c.row(10)
        c.snapshot("01_link_no_cable")
        c.press("left", 4, 10)
        assert "SAME GB" in c.row(5) and "NO LINK" not in c.row(12)
        c.press("right", 4, 10)
        c.press("start", 4, 230)
        assert "NO LINK" in c.row(12) and "THE SPIRAL" in c.row(13)
        c.press("b", 4, 30)
        assert "THE SPIRAL" in c.row(14), c.row(14)
        assert "UP:CONTINUE" in c.row(10), c.row(10)
        c.press("down", 3, 20)
        assert "SAME GB" in c.row(5)
        assert "THE SPIRAL" in c.row(13), c.row(13)
        c.snapshot("02_same_gb_spiral")
        c.press("start", 4, 300)
        hgt, gmap = sym(args.rom, "hgt"), sym(args.rom, "gmap")
        nx, ny = sym(args.rom, "nestx"), sym(args.rom, "nesty")
        rows = "".join(maps.MAPS[4][2])
        assert mem[0xFF4A] == 128
        assert mem[gmap] == 5
        assert tuple(mem[hgt:hgt + 1024]) == tuple(H[cell] for cell in rows)
        black, red = rows.index("Y"), rows.index("R")
        assert (mem[nx], mem[ny], mem[nx + 1], mem[ny + 1]) == (black % 32, black // 32, red % 32, red // 32)
        c.snapshot("03_same_gb_live")
        c.press("start", 16, 30)
        c.press("a", 16, 30)
        assert "NO SAVE IN THIS MODE" in c.row(16), c.row(16)
    finally:
        c.pyboy.stop(save=False)
    print("GBC versus map smoke PASS: keypad cycles/maps wrap; difficulty kept; no-cable retry and return; Spiral in local versus with original battery save protected.")


if __name__ == "__main__":
    main()
