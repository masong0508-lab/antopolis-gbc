#!/usr/bin/env python3
"""Link two native cartridge instances through PyBoy's shared-byte transport.

The transport synchronizes bytes, not physical clock edges. This proves
game-side setup/input behavior, not tolerances on a physical serial cable.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier, BrokenBarrierError

from pyboy import PyBoy

from gbc_hand_map_smoke import H, sym
from gbc_queen_safety_smoke import Cartridge, battery_fixture
import make_hand_maps as maps


class Cable:
    def __init__(self, bad_map):
        self.slots = [0, 0]
        self.barrier = Barrier(2)
        self.bad_map = bad_map
        self.host = None
        self.sent = 0
        self.injected = False

    def write(self, slot, val):
        if self.host == slot:
            self.sent += 1
            if self.bad_map and self.sent == 4:
                assert val == 5, f"expected host map at fourth setup byte, got {val}"
                val = 7  # outside valid Random + six authored IDs
                self.injected = True
        self.slots[slot] = val

    def read(self, slot):
        if self.host is None and set(self.slots) == in ({0x5F, 0xA4}, {0x60, 0xA5}):
            self.host = self.slots.index(min(self.slots))
        return self.slots[slot] if not self.barrier.broken else 255

    def synchronize(self):
        try:
            self.barrier.wait(5)
        except BrokenBarrierError:
            pass


def run(host_rom, guest_rom, bad_map, orders_rom=None, reject_version=False):
    cable = Cable(bad_map)
    lobby = Barrier(2)

    def peer(host):
        rom = host_rom if host else guest_rom
        c = Cartridge.__new__(Cartridge)
        c.pyboy = PyBoy(str(rom), ram_file=battery_fixture(False, False), window="null",
                        cgb=True, sound_volume=0, serial_shared_memory=cable,
                        serial_interrupt_based=True)
        c.pyboy.set_emulation_speed(0)
        try:
            c.boot_title()
            for _ in range(5 if host else 1):
                c.press("select", 4, 8)
            c.press("right" if host else "left", 4, 6)
            c.press("down", 3, 20)
            lobby.wait(5)
            c.pyboy.button_press("right")
            if host:
                c.pyboy.button_press("start")
            c.tick(4)
            c.pyboy.button_release("right")
            if host:
                c.pyboy.button_release("start")
            c.tick(210)
            mem = c.pyboy.memory
            if reject_version:
                assert c.row(0).startswith("2 PLAYERS"), c.row(0)
                if host:
                    assert "NO LINK! TRY AGAIN" in c.row(12), c.row(12)
                return
            if bad_map:
                if not host:
                    assert "LINK LOST" in c.row(12), c.row(12)
                    assert c.row(0).startswith("2 PLAYERS"), c.row(0)
                    assert mem[sym(rom, "mapsel")] == 1, "failed setup clobbered guest map"
                    assert "EASY" in c.row(10), "failed setup clobbered guest difficulty"
                return
            assert mem[0xFF4A] == 128, "linked world never loaded"
            assert mem[sym(rom, "gmap")] == 5, "host map did not reach the guest"
            hgt = sym(rom, "hgt")
            rows = "".join(maps.MAPS[4][2])
            assert tuple(mem[hgt:hgt + 1024]) == tuple(H[cell] for cell in rows)
            assert c.row(1).startswith("Q4/4"), c.row(1)  # Host chose HARD, guest chose EASY.
            cx = sym(rom, "cx")
            before = mem[cx]
            c.press("right" if host else "left", 12, 8)
            delta = (mem[cx] - before) * (1 if host else -1)
            assert delta > 0, (host, before, mem[cx])
            if orders_rom:
                def paired_press(key):
                    if host:
                        c.pyboy.button_press(key)
                    c.tick(18)
                    if host:
                        c.pyboy.button_release(key)
                    c.tick(40)
                paired_press("start")
                assert "COLONY COMMAND" in c.row(0), c.row(0)
                paired_press("select")
                # BIP 12 and later all provide Orders; BIP 11 peers do not.
                # Detect the exact tested ROM capability from the linker file.
                if "DEF _colony_orders_tiles " in rom.with_suffix(".noi").read_text():
                    assert c.row(3).strip() == "COLONY ORDERS", c.row(3)
                    assert "THE SPIRAL" in c.row(4), c.row(4)
                    assert ("BLACK" if host else "RED") in c.row(7), c.row(7)
                else:
                    assert "YOUR MISSION" in c.row(3), c.row(3)
                paired_press("start")
                assert mem[0xFF4A] == 128
                before = mem[cx]
                c.press("left" if host else "right", 12, 8)
                assert mem[cx] != before
                c.tick(160)
                assert mem[0xFF4A] == 128 and mem[sym(rom, "gmap")] == 5

        finally:
            c.pyboy.stop(save=False)

    with ThreadPoolExecutor(2) as pool:
        peers = [pool.submit(peer, host) for host in (True, False)]
        for p in peers:
            p.result()
    if reject_version:
        assert cable.sent == 0, "mixed revision reached seed/map transfer"
        return
    assert cable.sent >= 4, "setup did not transfer all four bytes"
    assert cable.injected == bad_map


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", type=Path)
    ap.add_argument("--legacy-guest", type=Path)
    ap.add_argument("--reject-legacy", type=Path)
    ap.add_argument("--orders", action="store_true", help="also exercise Orders pause/resume through the cable")
    args = ap.parse_args()
    orders = args.rom if args.orders else None
    run(args.rom, args.rom, False, orders)
    run(args.rom, args.rom, True)
    if args.legacy_guest:
        run(args.rom, args.legacy_guest, False, orders)
        run(args.legacy_guest, args.rom, False, orders)
    if args.reject_legacy:
        run(args.rom, args.reject_legacy, False, reject_version=True)
        run(args.reject_legacy, args.rom, False, reject_version=True)
        print("Both BIP27 / BIP28 pairings rejected before seed transfer.")
    print("GBC linked ROMs PASS: both receive host Spiral + Hard, both cursors move, invalid map leaves guest setup intact"
          + ("; both mixed-build host pairings also pass." if args.legacy_guest else "."))


if __name__ == "__main__":
    main()
