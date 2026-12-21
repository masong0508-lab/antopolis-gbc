#!/usr/bin/env python3
"""One poll switches to a worker on a berry and then moves or hits a wall."""
import argparse, hashlib, json
from pathlib import Path
from gbc_eye_response_smoke import Trace, viewport
from gbc_pilot_safety_smoke import Cartridge, fixture as pilot_fixture, checksum

def fixture(mode):
    data, workers = pilot_fixture("switch-forward")
    data = bytearray(data)
    pos = 338 + 22 * 4 + 22 // 8
    data[pos] = 1 << (22 & 7)             # berry on the new pilot, not the next step
    if mode == "blocked":
        data[82 + (22 * 32 + 23) // 4] &= ~(3 << 6)
    data[616] = checksum(data[64:616])
    return bytes(data), workers

def run(rom, out, mode):
    out.mkdir(parents=True, exist_ok=True)
    c = Cartridge(rom, mode, out, make_fixture=fixture)
    try:
        assert c.load_save() and "ANT 1" in c.row(0)
        t = Trace(c, rom, mode)
        t.press(["a", "up"], 3, 105)
        cell = [22 if mode == "blocked" else 23, 22]
        assert c.cursor() == cell and c.workers()[1]["carry"] and c.tile("food", 22, 22) == 0
        assert "ANT 2" in c.row(0) and len(t.rays) == 20
        notice = c.row(14).strip()
        view = [hashlib.sha256(v).hexdigest() for v in viewport(c)]
        t.tick(205)
        guide = c.row(14).strip()
        return dict(mode=mode, cell=cell, notice=notice, guide=guide, viewport=view, rays=len(t.rays))
    finally:
        c.pyboy.stop(save=False)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom", type=Path)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    cases = [run(a.rom.resolve(), a.out.resolve(), mode) for mode in ("walk", "blocked")]
    expected = "FOOD PICKED UP"
    result = {"rom_sha256": hashlib.sha256(a.rom.read_bytes()).hexdigest(), "cases": cases}
    (a.out / "switch-pickup.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)
    assert all(c["notice"] == expected and c["guide"] != expected for c in cases), cases
