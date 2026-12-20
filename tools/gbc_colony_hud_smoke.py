#!/usr/bin/env python3
"""Drive the stock GBC colony HUD via ordinary keys; inspect actual VRAM."""
import argparse
from pathlib import Path
from gbc_queen_safety_smoke import Cartridge


def hint_writes(rom, out):
    """Count real live tile writes by hooking the GBDK call, not game logic."""
    c = Cartridge(rom, False, False, out)
    writes = 0
    active = False
    try:
        c.boot_title()
        c.press("start", 4, 450)
        c.pyboy.button_press("select")
        c.pyboy.button_press("up")
        c.tick(28)
        c.pyboy.button_release("up")
        addr = next(int(line.split()[2], 16) for line in rom.with_suffix(".noi").read_text().splitlines()
                    if line.startswith("DEF _set_win_tile_xy "))
        def hook(_):
            nonlocal active, writes
            r = c.pyboy.register_file
            # SDCC passes x in A, y in E and tile on the stack.
            if r.E != 1 or c.pyboy.memory[0xFF4F] & 1:
                return
            if r.A == 0:
                active = c.pyboy.memory[r.SP + 2] == 152  # F in FAST FORWARD
            if active:
                writes += 1
        c.pyboy.hook_register(1, addr, hook, None)
        c.press("b", 8, 340)
    finally:
        c.pyboy.stop(save=False)
    return writes


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", type=Path)
    ap.add_argument("--out", type=Path, default=Path("build/colony-hud"))
    ap.add_argument("--baseline", type=Path)
    opt = ap.parse_args()
    opt.out.mkdir(parents=True, exist_ok=True)
    c = Cartridge(opt.rom, False, False, opt.out)
    mem = c.pyboy.memory

    def attr():
        bank = mem[0xFF4F] & 1
        mem[0xFF4F] = 1
        try:
            return tuple(v & 7 for v in mem[0x9C20:0x9C34])
        finally:
            mem[0xFF4F] = bank

    def until(text, frames=400):
        for _ in range(frames // 4):
            if text in c.row(1):
                return
            c.tick(4)
        assert text in c.row(1), (text, c.row(1))

    def stats():
        until("Q")
        assert c.row(1).startswith("Q")
        assert attr()[:18] == tuple(2 if i in (0, 6, 10, 14) else 1 for i in range(18)), attr()

    try:
        c.boot_title()
        c.press("start", 4, 450)
        stats()
        c.pyboy.button_press("select")
        c.pyboy.button_press("up")  # consume the modifier without a release flood
        c.tick(12)
        c.pyboy.button_release("up")
        until("A:TRADE B:FAST")
        assert attr() == (2,) * 20
        c.press("b", 8, 10)
        until("FAST FORWARD ON")
        assert attr() == (1,) * 20, attr()
        c.snapshot("01_hint")
        until("A:TRADE B:FAST S:EYE")
        assert attr() == (2,) * 20
        c.snapshot("02_shortcuts")
        c.pyboy.button_release("select")
        c.tick(24)
        stats()
        assert c.row(1).endswith("FF")
        assert attr()[18:] == (2, 2)
        c.snapshot("03_stats")
        c.press("start", 12, 30)
        assert "COLONY COMMAND" in c.row(0)
        c.press("start", 12, 36)
        stats()
        c.press("start", 12, 40)
        c.press("b", 12, 30)
        c.press("b", 12, 350)
        c.press("down", 4, 25)
        c.press("start", 4, 400)
        stats()
        c.pyboy.button_press("select")
        c.tick(36)
        assert "A:TRADE B:FAST U/D" in c.row(1), c.row(1)
        assert "EYE" not in c.row(1)
        c.snapshot("04_versus_only_commands")
    finally:
        c.pyboy.stop(save=False)
    writes = hint_writes(opt.rom, opt.out)
    assert writes == 20, writes
    if opt.baseline:
        old = hint_writes(opt.baseline, opt.out)
        assert old == 240, old
        print(f"Unchanged action-hint tile writes: {old} → {writes} on matched keypad route")
    print("GBC colony HUD PASS: hints, held shortcuts, palette restoration, pause/return and Versus guidance")


if __name__ == "__main__":
    main()
