#!/usr/bin/env python3
"""Check the live GBC Select-to-flood action through an original-format save."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re

from gbc_queen_safety_smoke import Cartridge, battery_fixture, checksum


def run(rom, out, wet):
    out.mkdir(parents=True, exist_ok=True)
    cart = Cartridge(rom, False, False, out)
    try:
        save = bytearray(battery_fixture(False, False).getvalue())
        # At the upper-right corner the kernel clips to a 2x2 patch.
        x, y = 31, 0
        save[73:75] = bytes((x, y))
        save[338:466] = bytes(128)
        heights = [0] * 1024
        heights[26 * 32 + 4] = 1
        heights[5 * 32 + 27] = 1
        # The hill must remain dry; the shallow berry tile must not.
        if not wet:
            heights[31] = 1
            heights[30] = 3
        save[82:338] = bytes(sum(heights[i + j] << (2 * j) for j in range(4))
                             for i in range(0, 1024, 4))
        if not wet:
            save[341] = 0x80  # (31,0) edible, already standing on shallow land
        save[466:616] = bytes(150)
        save[616] = checksum(save[64:616])
        # Restart cleanly with the fixture while keeping the same ROM.
        cart.pyboy.stop(save=False)
        from pyboy import PyBoy
        cart.pyboy = PyBoy(str(rom), ram_file=io.BytesIO(save), window="null", cgb=True, sound_volume=0)
        cart.pyboy.set_emulation_speed(0)
        cart.boot_title()
        assert "UP:CONTINUE" in cart.row(10), "fixture not accepted"
        cart.press("up", 3, 0)
        cart.tick(95)
        assert [cart.pyboy.memory[a] for a in cart.cursor] == [x, y], "saved fixture did not load"
        map_text = rom.with_suffix(".map").read_text()
        def addr(n):
            return int(re.search(r"([0-9A-Fa-f]{8})\s+_" + n + r"\b", map_text)[1], 16)
        def state():
            return {"mana": cart.pyboy.memory[addr("mana")],
                    "heights": list(cart.pyboy.memory[addr("hgt") + 30:addr("hgt") + 32]),
                    "food": cart.pyboy.memory[addr("food") + 31],
                    "notice": cart.row(1).strip()}
        before = state()
        assert before["mana"] >= 8
        assert before["heights"] == ([0, 0] if wet else [3, 1]), before
        if not wet:
            assert before["food"] == 1, before
        cart.press("select", 13, 18)
        after = state()
        if wet:
            assert after["mana"] >= before["mana"], ("water-only flood charged mana", before, after)
            assert after["heights"] == before["heights"] and "NO LAND TO FLOOD" in after["notice"], after
        else:
            assert after["heights"] == [2, 0] and after["food"] == 0, (before, after)
            assert before["mana"] - after["mana"] in (7, 8), (before, after)
            assert "GROUND FLOODED" in after["notice"], after
        cart.snapshot("water-only" if wet else "flooded-edge")
        return {"before": before, "after": after}
    finally:
        cart.pyboy.stop(save=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom", type=Path)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    rom, out = args.rom.resolve(), args.out.resolve()
    result = {"result": "PASS", "rom_sha256": hashlib.sha256(rom.read_bytes()).hexdigest(),
              "edge": run(rom, out, False), "water_only": run(rom, out, True)}
    (out / "flood.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)
