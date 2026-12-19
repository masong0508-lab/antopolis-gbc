#!/usr/bin/env python3
"""Check that the full scenario card follows real title/versus button input."""
import argparse
from pathlib import Path

from gbc_queen_safety_smoke import Cartridge
from gbc_versus_map_smoke import chord

SCENARIOS = (
    ("RANDOM", "A NEW WORLD", "SCOUT BERRIES"),
    ("THE MOAT", "CROSS THE MOAT", "RAISE A CROSSING"),
    ("TWIN ISLES", "ISLAND CAUSEWAYS", "GUARD THE LINKS"),
    ("THE MAZE", "WINDING PASSAGES", "USE SAND LANES"),
    ("HOURGLASS", "NARROW CROSSING", "GUARD MID BRIDGE"),
    ("THE SPIRAL", "FOLLOW THE SPIRAL", "CLIMB SAND RAMPS"),
    ("POND HOP", "HOP BETWEEN PONDS", "LINK THE ISLANDS"),
)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", type=Path)
    ap.add_argument("--out", type=Path, default=Path("build/map-brief"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    cart = Cartridge(args.rom, False, False, args.out)

    def card(i, title):
        name, terrain, tip = SCENARIOS[i]
        row = 14 if title else 13
        assert cart.row(row).rstrip() == "SEL MAP: " + name, cart.row(row)
        assert cart.row(row + 1).rstrip() == terrain, cart.row(row + 1)
        assert cart.row(16) == tip.ljust(17) + str(i + 1) + "/7", cart.row(16)
        if title:
            assert "CONTINUE" in cart.row(10)
            # Marching ants occupy the bottom scenery row, never the card.
            assert all(cart.pyboy.memory[0xFE00 + j * 4] >= 152 for j in range(5))
        else:
            assert "START:PLAY" in cart.row(15)

    try:
        cart.boot_title()
        card(0, True)
        chord(cart, "left")
        card(6, True)
        cart.snapshot("title-pond-hop")
        for i in range(7):
            cart.press("select", 4, 9)
            card(i, True)
        chord(cart, "right")
        card(0, True)
        cart.press("down", 4, 25)
        for i in range(7):
            card(i, False)
            if i < 6:
                cart.press("select", 4, 9)
        cart.snapshot("same-gb-pond-hop")
        cart.press("right", 4, 9)
        card(6, False)
        assert "LINK CABLE" in cart.row(5)
        assert "HOST SETS MAP" in cart.row(8)
        cart.press("start", 4, 230)
        assert "NO LINK" in cart.row(12)
        card(6, False)
        cart.snapshot("link-failed-pond-hop")
        cart.press("b", 4, 30)
        card(6, True)
    finally:
        cart.pyboy.stop(save=False)
    print("GBC scenario card PASS: seven cards in both menus, two-way wrap, launch prompts, failed link and return.")


if __name__ == "__main__":
    main()
