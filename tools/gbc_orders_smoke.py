#!/usr/bin/env python3
"""Verify the live pause dossier, guide page retention and actual clear calls."""
import argparse
from io import BytesIO
from pathlib import Path
from gbc_hand_map_smoke import sym
from gbc_queen_safety_smoke import Cartridge, battery_fixture, checksum
from pyboy import PyBoy


def enter(c, key="start"):
    c.press(key, 5, 450)
    assert c.pyboy.memory[0xFF4A] == 128, "colony did not begin"


def fn_addr(rom, name):
    return int(next(line.split()[2] for line in rom.with_suffix(".noi").read_text().splitlines()
                    if line.startswith(f"DEF _{name} ")), 16)


def clear_calls(rom, out, old):
    c = Cartridge(rom, False, False, out)
    total = {name: 0 for name in ("set_win_tile_xy", "set_win_tiles")}
    try:
        c.boot_title()
        enter(c)
        def hook(key):
            total[key] += 1
        for name in ("set_win_tile_xy",) if old else total:
            addr = fn_addr(rom, name)
            c.pyboy.hook_register(int(addr >= 0x4000), addr, hook, name)
        c.press("start", 10, 48)
        assert "COLONY COMMAND" in c.row(0)
    finally:
        c.pyboy.stop(save=False)
    return total


def guide_pages(rom, out):
    c = Cartridge(rom, False, False, out)
    mem = c.pyboy.memory
    pages = []
    try:
        c.boot_title()
        enter(c)
        c.press("start", 12, 70)
        for i in range(31):
            cols = tuple(c.row(y) for y in range(2, 16))
            bank = mem[0xFF4F] & 1
            mem[0xFF4F] = 1
            try:
                attr = tuple(tuple(mem[0x9C00 + y * 32:0x9C14 + y * 32])
                             for y in range(3, 16))
            finally:
                mem[0xFF4F] = bank
            pages.append((cols, attr))
            if i < 30:
                c.press("down", 6, 22)
    finally:
        c.pyboy.stop(save=False)
    return pages


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", type=Path)
    ap.add_argument("--baseline", type=Path)
    ap.add_argument("--out", type=Path, default=Path("build/colony-orders"))
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    # An original-format SRAM fixture with earned Flood and Egg perks.
    # The stock save loader, not a RAM patch, supplies the adjusted costs.
    raw = bytearray(battery_fixture(False, False).getvalue())
    raw[66] = 3 << 2
    raw[616] = checksum(raw[64:616])
    perk_cart = Cartridge.__new__(Cartridge)
    perk_cart.out = a.out
    perk_cart.pyboy = PyBoy(str(a.rom), ram_file=BytesIO(raw), window="null",
                           cgb=True, sound_volume=0)
    perk_cart.pyboy.set_emulation_speed(0)
    try:
        perk_cart.boot_title()
        assert "UP:CONTINUE" in perk_cart.row(10), perk_cart.row(10)
        enter(perk_cart, "up")
        perk_cart.press("start", 12, 55)
        perk_cart.press("select", 12, 45)
        assert perk_cart.row(10).strip() == "HATCH NEEDS 2 FOOD", perk_cart.row(10)
        assert perk_cart.row(11).strip() == "FLOOD COST 4 MANA", perk_cart.row(11)
    finally:
        perk_cart.pyboy.stop(save=False)
    c = Cartridge(a.rom, False, False, a.out)
    mem = c.pyboy.memory
    hgt, food = (sym(a.rom, n) for n in ("hgt", "food"))
    qhp, gm, etk = (sym(a.rom, n) for n in ("qhp", "gmap", "etk"))

    def paused():
        c.press("start", 12, 55)
        assert "COLONY COMMAND" in c.row(0)

    def card(map_id, name, tip, versus, team=0):
        c.press("select", 12, 55)
        assert c.row(1).startswith("SELECT: GUIDE"), c.row(1)
        assert c.row(3).strip() == "COLONY ORDERS", c.row(3)
        assert c.row(4).strip() == "MAP: " + name, c.row(4)
        assert c.row(5).strip() == tip, c.row(5)
        assert mem[gm] == map_id
        assert ("YOU ARE RED" if team else "YOU ARE BLACK") in c.row(7)
        assert c.row(8).strip() == f"QUEENS YOU {mem[qhp + team]} FOE {mem[qhp + (team ^ 1)]}", c.row(8)
        assert "MANA" in c.row(9) and "FOOD" in c.row(9)
        assert "HATCH NEEDS" in c.row(10) and "FOOD" in c.row(10)
        assert "FLOOD COST" in c.row(11)
        assert "RAISE OR LOWER 1 MP" in c.row(12)
        assert "DEFEAT THE RIVAL" in c.row(15)
        if versus:
            assert "VERSUS: NO ELECTION" in c.row(13)
            assert "KEEP YOUR QUEEN SAFE" in c.row(14)
        else:
            assert "APPROVAL" in c.row(13) and "GAME SEC" in c.row(14)
            remaining = max(0, 450 - int.from_bytes(bytes(mem[etk:etk + 2]), "little"))
            assert int(c.row(14)[8:10]) == (remaining * 2 + 14) // 15

    try:
        c.boot_title()
        for _ in range(5):
            c.press("select", 4, 9)
        enter(c)
        paused()
        c.press("right", 5, 20)
        before = tuple(c.row(r) for r in range(2, 16))
        assert "YOUR MISSION" not in before
        frozen = bytes(mem[hgt:hgt + 1024]), bytes(mem[food:food + 1024])
        card(5, "THE SPIRAL", "CLIMB SAND RAMPS", False)
        vote_clock = bytes(mem[etk:etk + 2])
        c.tick(360)
        assert bytes(mem[etk:etk + 2]) == vote_clock
        assert (bytes(mem[hgt:hgt + 1024]), bytes(mem[food:food + 1024])) == frozen
        c.snapshot("01_spiral_orders")
        c.press("select", 12, 48)
        assert tuple(c.row(r) for r in range(2, 16)) == before
        c.press("select", 12, 48)
        c.press("a", 12, 30)
        assert "A AGAIN: OVERWRITE" in c.row(16)
        c.press("select", 12, 40)
        assert "A AGAIN: OVERWRITE" in c.row(16), c.row(16)
        c.press("a", 12, 40)
        assert "GAME SAVED!" in c.row(16)
        c.press("start", 12, 38)
        assert mem[0xFF4A] == 128
        paused()
        c.press("b", 12, 25)
        c.press("select", 12, 36)
        assert "B AGAIN: QUIT" in c.row(16)
        c.press("b", 12, 350)
        c.press("select", 5, 16)
        c.press("down", 4, 25)
        enter(c)
        paused()
        card(6, "POND HOP", "LINK THE ISLANDS", True)
        c.press("a", 12, 32)
        assert "NO SAVE IN THIS MODE" in c.row(16)
        c.snapshot("02_local_versus_orders")
        c.press("start", 12, 55)
        c.tick(260)
        assert mem[0xFF4A] == 128
        # A longer real turn crosses the 30 s controller handoff without
        # any game RAM changes or artificial fast-forward.
        for _ in range(24):
            if "P2 RED: YOUR TURN" in c.row(6):
                break
            c.tick(100)
        assert "P2 RED: YOUR TURN" in c.row(6), c.row(6)
        c.press("start", 12, 75)
        assert mem[0xFF4A] == 128
        paused()
        card(6, "POND HOP", "LINK THE ISLANDS", True, team=1)
        c.snapshot("03_local_versus_red_orders")
    finally:
        c.pyboy.stop(save=False)
    current = clear_calls(a.rom, a.out, False)
    assert current["set_win_tiles"] == 38, current
    if a.baseline:
        prior = clear_calls(a.baseline, a.out, True)
        assert prior["set_win_tile_xy"] - current["set_win_tile_xy"] >= 700, (prior, current)
        print("Matching pause route, GBDK tile calls", prior, "→", current)
        earlier, later = guide_pages(a.baseline, a.out), guide_pages(a.rom, a.out)
        assert len(set(earlier)) == 30, "Baseline did not scroll every available Guide page"
        assert earlier == later, "Guide tiles or heading palettes changed"
        print("Guide tile and palette parity: 30 distinct pages and one clamped repeat")
    print("GBC colony Orders PASS: live map, objective, rules, frozen world, guide restoration, save/quit and Versus.")


if __name__ == "__main__":
    main()
