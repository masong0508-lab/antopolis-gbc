#!/usr/bin/env python3
"""Real-ROM ANT EYE arrival, short-pulse, work-count and viewport regressions."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from gbc_pilot_safety_smoke import Cartridge
from gbc_queen_safety_smoke import battery_fixture, checksum


HOOKS = ("joypad", "view_col", "eye_pack_column", "eye_food_hint", "eye_occ_pair",
         "eye_ui_notice", "eye_ui_ahead", "eye_bite_target", "set_win_tile_xy",
         "set_win_tiles", "set_bkg_data", "eye_ui_scent")
SLICE_CASES = ("bite", "switch", "exit", "priority", "turn", "turn-held")
# Keep watching these when exported, but the no-ray build can omit the column renderer.
NO_RAY_OPTIONAL_HOOKS = {"view_col", "eye_pack_column", "set_win_tiles"}
REQUIRED_HOOKS = {
    # These cases report counts for all hooks.
    **dict.fromkeys(("empty", "loaded", *SLICE_CASES), HOOKS),
    "no-ray": tuple(name for name in HOOKS if name not in NO_RAY_OPTIONAL_HOOKS),
    "repeat": ("view_col", "joypad"),
    "sweep-boundary": ("view_col", "joypad", "eye_pack_column"),
    "double-a": ("eye_occ_pair",),
    "tap-turn": ("view_col",),
    "tap-walk": ("view_col", "eye_occ_pair"),
    "opposed-input": ("view_col", "eye_occ_pair"),
    "tap-scent": ("view_col", "eye_ui_notice"),
    "repeat-cross-tap": ("view_col", "joypad"),
    "scent-exit-priority": ("view_col", "waitpadup"),
    "scent-bite-priority": ("view_col", "eye_bite_target"),
    "chords": ("eye_bite_target",),
}


def fixture(case):
    ram = bytearray(battery_fixture(False, False).getvalue())
    heights = [1] * 1024
    workers = [(10, 10, 1)]
    ram[338:466] = bytes(128)
    if case == "food":
        heights[10 * 32 + 11] = 3
        heights[11 * 32 + 11] = 2
        ram[338 + 10 * 4 + 1] = 1 << 3
    elif case == "home":
        heights = [3] * 1024
        heights[26 * 32 + 4] = heights[5 * 32 + 27] = 1
        heights[27 * 32 + 4] = 2
        workers = [(3, 26, 5)]
        ram[75] = 11
    else:
        # Reproduce the original missed-bite probe exactly.
        heights = [((y * 19 + x * 29) % 11) % 4 for y in range(32) for x in range(32)]
        heights[26 * 32 + 4] = heights[5 * 32 + 27] = heights[10 * 32 + 10] = 1
        workers = [(10, 10, 1 if case == "empty" else 5)]
        if case in ("bite", "switch", "double-a", "priority", "chords", "scene"):
            heights[10 * 32 + 11] = 1
            workers.append((11, 10, 7 if case == "scene" else 3))
        if case in ("switch", "double-a", "priority"):
            heights[20 * 32 + 20] = 1
            workers.append((20, 20, 1))
        if case == "scene":
            heights[10 * 32 + 9] = 1
        if case in ("tap-walk", "opposed-input"):
            heights[10 * 32 + 11] = 1
    ram[73:75] = bytes(workers[0][:2])
    ram[82:338] = bytes(sum(heights[i + j] << (2 * j) for j in range(4))
                        for i in range(0, 1024, 4))
    ram[466:616] = bytes(150)
    for i, worker in enumerate(workers):
        ram[466 + 3*i:469 + 3*i] = bytes(worker)
    ram[616] = checksum(ram[64:616])
    return bytes(ram), len(workers)


class Trace:
    def __init__(self, cart, rom, case):
        self.cart = cart
        self.events = []
        self.frame = 0
        self.map_frame = None
        self.exit_scent = []
        self.watch_eye_exit = False
        self.exit_trace = None
        self.start_edge = None
        self.vblanks = []
        self.rays = []
        self.heading_at_ray = []
        symbol_path = rom.with_suffix(".noi")
        self.symbols = {n: int(v, 16) for _, n, v in
                        (line.split() for line in symbol_path.read_text().splitlines()
                         if line.startswith("DEF "))}
        required = ["_sys_time", *("_" + name for name in REQUIRED_HOOKS.get(case, ()))]
        if case in ("no-ray", "sweep-boundary", "repeat", "turn", "turn-held", "tap-turn", "tap-walk", "tap-scent", "repeat-cross-tap", "opposed-input"):
            required.append("_vang")
        missing = [name for name in required if name not in self.symbols]
        if missing:
            raise RuntimeError(f"{case}: missing required symbols in {symbol_path}: {', '.join(missing)}")
        self.angle_addr = self.symbols.get("_vang")
        self.last_angle = cart.pyboy.memory[self.angle_addr] if self.angle_addr is not None else None
        for name in HOOKS:
            address = self.symbols.get("_" + name)
            if address is not None:
                bank = address >> 16 or int(address >= 0x4000)
                cart.pyboy.hook_register(bank, address & 0xffff, self.hook, name)
        if case == "scent-exit-priority":
            # The return path waits for button release after switching the
            # window back, before the map AI can move the carrying worker.
            cart.pyboy.hook_register(0, self.symbols["_waitpadup"], self.eye_exit, None)
        # Optional injected joypad levels, one per joypad() call, applied at
        # the routine's final RET. Frame-sized presses cannot place two
        # rises inside one ~3-frame CGB double-speed sweep slice reliably.
        self.arm = None
        self.inject = []
        self.arm_by_column = {}
        joypad = self.symbols.get("_joypad")
        if joypad is not None:
            rom = cart.pyboy.memory
            ret = next(a for a in range(joypad, joypad + 48) if rom[0, a] == 0xC9)
            cart.pyboy.hook_register(0, ret, self.joypad_ret, None)

    def eye_exit(self, _):
        if self.watch_eye_exit and not self.exit_scent:
            self.exit_scent.append(self.cart.tile("ph",10,10))
            if self.start_edge is not None:
                cycles, event_index = self.start_edge
                self.exit_trace = {
                    "sample_to_release_fence_guest_cycles": self.cart.pyboy._cycles() - cycles,
                    "work_after_start": dict(Counter(name for _,name,_ in self.events[event_index:]
                        if name in ("view_col", "eye_pack_column", "set_bkg_data"))),
                    "vram_bank_at_release_fence": self.cart.pyboy.memory[0xff4f] & 1,
                }

    def joypad_ret(self, _):
        if self.inject:
            regs = self.cart.pyboy.register_file
            pulse = self.inject.pop(0)
            regs.A = regs.A | pulse
            if self.watch_eye_exit and pulse & 0x80:
                self.start_edge = (self.cart.pyboy._cycles(), len(self.events))

    def hook(self, name):
        if name in ("joypad", "view_col") and self.angle_addr is not None:
            # Track the camera itself, not formatter calls. Two raw
            # angles can show the same target and compass label.
            angle = self.cart.pyboy.memory[self.angle_addr]
            if angle != self.last_angle:
                self.heading_at_ray.append(len(self.rays))
                self.last_angle = angle
        if name == "view_col":
            # GBDK's banked-call ABI stacks the return/bank trampoline
            # and caller return address (six bytes) before these five args.
            args = self.cart.pyboy.register_file.SP + 6
            self.rays.append(tuple(self.cart.pyboy.memory[args:args + 5]))
            col = self.rays[-1][0]
            if col in self.arm_by_column:
                assert not self.inject
                self.inject = self.arm_by_column.pop(col)
            if self.arm is not None and self.rays[-1][0] % 2 == 0:
                # First column of a two-column input slice: queue levels for
                # its six samples (rise, release, rise, then held).
                self.inject, self.arm = self.arm, None
        self.events.append((self.frame, name, self.cart.pyboy.memory[0xff4f] & 1))

    def tick(self, n):
        for _ in range(n):
            self.frame += 1
            self.cart.pyboy.tick(1, False, False)
            addr = self.symbols["_sys_time"]
            mem = self.cart.pyboy.memory
            self.vblanks.append(mem[addr] | (mem[addr + 1] << 8))
            if self.map_frame is None and mem[0xff4a] == 128:
                self.map_frame = self.frame

    def press(self, keys, duration=3, after=150):
        for key in keys:
            self.cart.pyboy.button_press(key)
        self.tick(duration)
        for key in keys:
            self.cart.pyboy.button_release(key)
        self.tick(after)

    def clear(self):
        self.frame = 0
        self.events.clear()
        self.vblanks.clear()
        self.rays.clear()
        self.heading_at_ray.clear()
        if self.angle_addr is not None:
            self.last_angle = self.cart.pyboy.memory[self.angle_addr]

    def frames(self, name):
        return [f for f, n, _ in self.events if n == name]

    def counts(self):
        return dict(Counter(n for _, n, _ in self.events))


def viewport(cart):
    # Read the same signed/unsigned character addresses the LCD uses.
    mem = cart.pyboy.memory
    bank = mem[0xff4f] & 1
    try:
        cells = [0x9c00 + y * 32 + x for y in range(2, 14) for x in range(20)]
        mem[0xff4f] = 0
        indices = [mem[a] for a in cells]
        mem[0xff4f] = 1
        attrs = bytes(mem[a] for a in cells)
        assert all(a & 8 for a in attrs), "Viewport must select VRAM bank 1"
        pixels = bytearray()
        for index in indices:
            addr = (0x8000 + index * 16 if mem[0xff40] & 16 else
                    0x9000 + ((index + 128) % 256 - 128) * 16)
            pixels.extend(mem[addr:addr + 16])
        assert len(set(indices)) == 240 and len(pixels) == 3840
        return attrs, bytes(pixels)
    finally:
        mem[0xff4f] = bank


# SHA-256 over all 240 attributes and all 240 displayed 16-byte patterns,
# in screen order. Captured from the original 12102ac cartridge.
GOLD = {
    "carrier": [
        "126390a2ad4fa939e2acbca7c0e4cc473f2d1fb2aa4196aba539834bea197793",
        "2057eae450881c72b86ddfa9fbf8920602bc23dd51c73912acec4e4e790c2691"
    ],
    "turn": [
        "acb6f4c6e4b724e15174b749653b2b7dab35259dfc07e85c02d831089d39af17",
        "577e08b3ebfa5b0c024e681e00b604bd5de4e183cf85eff0ba99f843a7e882ff"
    ],
    "back": [
        "126390a2ad4fa939e2acbca7c0e4cc473f2d1fb2aa4196aba539834bea197793",
        "2057eae450881c72b86ddfa9fbf8920602bc23dd51c73912acec4e4e790c2691"
    ],
    "scent": [
        "126390a2ad4fa939e2acbca7c0e4cc473f2d1fb2aa4196aba539834bea197793",
        "2057eae450881c72b86ddfa9fbf8920602bc23dd51c73912acec4e4e790c2691"
    ],
    "scent_ahead": [
        "0a2ced1aeefe48f2a88a37407483aa61c30438c7e42ec7337454431a1a17a333",
        "43b16f52a5d20d72d55cab68650851ecc97e6aee36506eae120f1046f6380a8a"
    ]
}


def run(rom, case, out):
    cart = Cartridge(rom, case, out, make_fixture=fixture)
    record = {"case": case, "failures": []}

    def check(label, condition):
        if not condition:
            record["failures"].append(label)

    try:
        assert cart.load_save()
        t = Trace(cart, rom, case)
        if case in ("food", "home"):
            x, y = cart.cursor()
            record["guide"] = cart.row(14).strip()
            check("south ramp guidance", record["guide"] ==
                  ("FOOD: SOUTH NEAR" if case == "food" else "DETOUR: SOUTH"))
            for key, dest in (("right", [x, y+1]), ("left", [x+1, y+1]), ("left", [x+1, y])):
                # Start facing east; turn south, east, then north.
                for _ in range(4):
                    t.press([key])
                t.press(["up"])
                check("walk to " + str(dest), cart.cursor() == dest)
            loaded = case == "food"
            record["arrival"] = [cart.row(14).strip(), cart.workers()[0],
                                 cart.tile("food", x+1, y), cart.tile("occ", x+1, y)]
            check("pickup/delivery", cart.workers()[0]["carry"] == loaded and
                  cart.row(14).strip() == ("FOOD PICKED UP" if loaded else "FOOD DELIVERED"))
            check("destination occupancy", cart.tile("occ", x+1, y) == (9 if loaded else 3))
            check("cleared old cell and food", cart.tile("occ", x+1, y+1) == 0 and
                  cart.tile("food", x+1, y) == 0)
            if not loaded:
                for key in ("start", "start", "a"):
                    t.press([key], 8, 80)
                saved = cart.battery()
                record["tribute"] = [saved[i] for i in (67, 75, 76)]
                check("original checksummed tribute save", "GAME SAVED!" in cart.row(16) and
                      checksum(saved[64:616]) == saved[616] and record["tribute"] == [1, 12, 51])
        elif case in ("empty", "loaded", "no-ray"):
            t.press(["b"])
            check("prior miss", cart.row(14).strip() == "NO ENEMY IN REACH")
            t.clear()
            t.press(["a"], 90, 60)
            record["held_a"] = t.counts()
            check("single HUD notice across held A", len(t.frames("eye_ui_notice")) == 1 and
                  cart.row(14).strip() == "NO OTHER WORKER")
            for fn in ("view_col", "eye_pack_column", "eye_food_hint", "eye_occ_pair"):
                check("unchanged scene: " + fn, not t.frames(fn))
            t.clear()
            t.press(["a"])
            check("release permits another A", len(t.frames("eye_ui_notice")) == 1)
            if case == "no-ray":
                t.clear()
                t.press(["right"], 2, 80)
                check("no-ray iterations keep sampling", not t.frames("view_col") and
                      len(set(t.frames("joypad"))) >= 78 and cart.pyboy.memory[t.symbols["_vang"]] == 1)
        elif case == "sweep-boundary":
            # Start a sweep with a real RIGHT press. Change heading near
            # its start, then again at the last two-column slice.
            # The already queued second sweep captures the latest pose.
            t.arm_by_column = {4: [0x01, 0, 0, 0, 0, 0],
                               18: [0x01, 0, 0, 0, 0, 0]}
            t.press(["right"], 2, 200)
            record["heading_at_ray"] = t.heading_at_ray
            record["sweep_angles"] = [ray[4] for ray in t.rays if ray[0] == 0]
            record["ray_count"] = len(t.rays)
            record["guest_frames_first_to_last_ray"] = (
                t.frames("view_col")[-1] - t.frames("view_col")[0] + 1
            )
            record["final_viewport_sha256"] = [
                hashlib.sha256(part).hexdigest() for part in viewport(cart)
            ]
            check("both boundary pulses sampled", not t.arm_by_column and not t.inject)
            check("both boundary turns acknowledged", len(t.heading_at_ray) == 3)
            check("old sweep and just one complete latest sweep",
                  t.rays == [(c,10,10,1,a) for a in (1,3) for c in range(20)])
            check("no idle pattern pack for the latest pose", len(t.frames("eye_pack_column")) == 40)
        elif case == "repeat":
            cart.pyboy.button_press("right")
            for _ in range(200):
                t.tick(1)
                if cart.pyboy.memory[t.symbols["_vang"]] == 3:
                    break
            cart.pyboy.button_release("right")
            t.tick(200)
            record["heading_at_ray"] = t.heading_at_ray
            check("held repeat on handled intervals 0,8,12", t.heading_at_ray == [0,16,24])
            check("complete sweep for each captured angle",
                  t.rays == [(c,10,10,1,a) for a in (1,2,3) for c in range(20)])
        elif case == "double-a":
            t.press(["right"], 2, 0)
            t.arm = [0x10, 0x00, 0x10, 0x10, 0x10, 0x10]   # J_A per joypad() call
            t.tick(150)
            check("both injected rises were sampled", t.arm is None and not t.inject)
            check("two rises in one slice switch once", cart.cursor() == [20, 20] and
                  len(t.frames("eye_occ_pair")) == 1)
        elif case in ("tap-turn", "tap-walk"):
            t.press(["right"], 2, 0)  # start a complete, stable East-ish sweep
            # Only the first joystick sample of the next render slice sees
            # this press. It has been released by the handled sample.
            t.arm = [0x02 if case == "tap-turn" else 0x04, 0, 0, 0, 0, 0]
            t.tick(150)
            check("one sampled pulse", t.arm is None and not t.inject)
            angle = cart.pyboy.memory[t.symbols["_vang"]]
            if case == "tap-turn":
                check("short LEFT turns once", angle == 0 and cart.cursor() == [10,10])
                expected = [(c,10,10,1,a) for a in (1,0) for c in range(20)]
            else:
                check("short UP walks once", angle == 1 and cart.cursor() == [11,10])
                check("one real worker move", len(t.frames("eye_occ_pair")) == 1)
                expected = [(c,x,10,1,1) for x in (10,11) for c in range(20)]
            check("both complete captured poses", t.rays == expected)
        elif case == "tap-scent":
            t.press(["left"], 2, 0)
            # Only one sample in the rendered slice sees SELECT.
            t.arm = [0x40, 0, 0, 0, 0, 0]
            t.tick(150)
            check("scent pulse reached sampling", t.arm is None and not t.inject)
            check("short SELECT marked the actual worker tile", cart.tile("ph",10,10)==255)
            check("short stationary scent leaves worker and facing put",
                  cart.cursor()==[10,10] and cart.pyboy.memory[t.symbols["_vang"]]==15)
            check("quick scent confirmed on HUD", cart.row(14).strip()=="SCENT MARKED")
            check("released scent never sticks ON", cart.row(17).strip()=="SEL SCENT  START MAP")
            check("one redraw of the same current pose on changed scent",
                  t.rays == [(c,10,10,1,15) for _ in range(2) for c in range(20)])
        elif case == "opposed-input":
            start = (cart.cursor(), cart.pyboy.memory[t.symbols["_vang"]])
            t.press(["left","right"],12,90)
            after_x = (cart.cursor(), cart.pyboy.memory[t.symbols["_vang"]])
            t.press(["up","down"],12,90)
            after_y = (cart.cursor(), cart.pyboy.memory[t.symbols["_vang"]])
            record["opposed_axes"] = [start,after_x,after_y]
            record["unneeded_rays"] = len(t.rays)
            check("opposed ANT EYE walks and turns are neutral", start==after_x==after_y)
            check("neutral input queues no view sweep", not t.rays and not t.frames("eye_occ_pair"))
            t.press(["left","right","up"],2,180)
            record["orthogonal_retained"] = [cart.cursor(), cart.pyboy.memory[t.symbols["_vang"]]]
            check("vertical input survives opposing horizontal pair",
                  cart.cursor()==[11,10] and cart.pyboy.memory[t.symbols["_vang"]]==start[1])
            check("only one real step and view pass", len(t.frames("eye_occ_pair"))==1 and len(t.rays)==20)
            t.clear()
            for direction in ("left","right"):
                cart.pyboy.button_press(direction)
            t.tick(12)
            cart.pyboy.button_release("left")
            t.tick(2)
            cart.pyboy.button_release("right")
            t.tick(160)
            resumed = cart.pyboy.memory[t.symbols["_vang"]]
            record["yaw_after_resolving_chord"] = resumed
            check("release to one direction resumes immediately once",
                  resumed == ((start[1]+1)&15) and len(t.rays)==20 and not t.frames("eye_occ_pair"))
        elif case == "scent-exit-priority":
            t.press(["left"],2,0)
            before = cart.tile("ph",10,10)
            t.watch_eye_exit = True
            t.arm = [0xC0]  # one SELECT + START pulse, at the first sample
            for _ in range(180):
                t.tick(1)
                if t.map_frame is not None: break
            check("exit and scent pulse reached sampling", t.arm is None and not t.inject)
            record["first_map_frame"] = t.map_frame
            record["scent_before_exit"] = before
            record["scent_at_exit_before_ai"] = t.exit_scent
            record["scent_after_return_frame"] = cart.tile("ph",10,10)
            check("START exits before buffered scent", t.map_frame is not None
                  and t.exit_scent == [before])
            record["exit_trace"] = t.exit_trace
            check("START skips in-flight packing, uploads and the next ray",
                  t.exit_trace is not None and not t.exit_trace["work_after_start"])
            check("START restores VRAM bank zero for map UI",
                  t.exit_trace is not None and t.exit_trace["vram_bank_at_release_fence"] == 0)
        elif case == "scent-bite-priority":
            t.press(["left"],2,0)
            t.arm = [0x60, 0, 0, 0, 0, 0]  # SELECT + B within the same slice
            t.tick(150)
            check("combined pulse reached sampling", t.arm is None and not t.inject)
            check("both actions were attempted once", cart.tile("ph",10,10)==255
                  and len(t.frames("eye_bite_target"))==1)
            check("scent confirms silently when bite has the message",
                  cart.row(14).strip()=="NO ENEMY IN REACH")
        elif case == "repeat-cross-tap":
            t.arm = [0x02, 0, 0, 0, 0, 0]  # LEFT tap while RIGHT remains held
            cart.pyboy.button_press("right")
            for _ in range(200):
                t.tick(1)
                if cart.pyboy.memory[t.symbols["_vang"]] == 3:
                    break
            cart.pyboy.button_release("right")
            t.tick(200)
            check("cross-tap reached sampling", t.arm is None and not t.inject)
            check("released opposite tap does not accelerate held repeat",
                  t.heading_at_ray == [0,16,24])
            record["heading_at_ray"] = t.heading_at_ray
        elif case in SLICE_CASES:
            # RIGHT on relative frames 1–2. Action entirely inside frames 5–7.
            t.press(["right"], 2, 2)
            keys = {"bite":["b"], "switch":["a"], "exit":["start"],
                    "priority":["start","a","b"], "turn":["a"], "turn-held":["a"]}[case]
            t.press(keys, 18 if case == "turn-held" else 3, 150)
            record["counts"] = t.counts()
            record["polls_1_72"] = [f for f in t.frames("joypad") if f <= 72]
            record["vblanks_1_72"] = (t.vblanks[71] - t.vblanks[0]) & 0xffff
            record["first_rays"] = t.frames("view_col")[:4]
            record["first_packs"] = t.frames("eye_pack_column")[:4]
            record["dispatch"] = {fn: t.frames(fn) for fn in ("eye_bite_target","eye_occ_pair","eye_ui_notice")}
            if case == "bite":
                check("mid-slice bite killed adjacent enemy", not cart.workers()[1]["alive"] and
                      cart.row(14).strip() == "ENEMY ANT DEFEATED")
            elif case == "switch":
                check("mid-slice switch", cart.cursor() == [20,20])
                check("switch completes both captured poses",
                      t.rays == [(c,x,x,1,1) for x in (10,20) for c in range(20)])
            elif case in ("exit", "priority"):
                record["map_frame"] = t.map_frame
                check("mid-slice START exits", cart.pyboy.memory[0xff4a] == 128)
                if case == "priority":
                    check("START precedes A/B", not t.frames("eye_bite_target") and
                          not t.frames("eye_occ_pair"))
            else:
                check("same-worker A during turn adds no sweep", len(t.frames("view_col")) == 20 and
                      len(t.frames("eye_pack_column")) == 20 and cart.row(14).strip() == "NO OTHER WORKER")
                check("direction release stopped turn", cart.pyboy.memory[t.symbols["_vang"]] == 1)
                check("one bank-1 rectangle + pattern upload per column",
                      len(t.frames("set_win_tiles")) == len(t.frames("set_bkg_data")) == 20 and
                      all(b == 1 for _, n, b in t.events if n in ("set_win_tiles","set_bkg_data")))
                check("HUD writes use bank zero", all(not b for _,n,b in t.events if n == "set_win_tile_xy"))
        elif case == "chords":
            t.press(["a","b"], 90, 60)
            check("sole-worker A+B bites once", not cart.workers()[1]["alive"] and
                  len(t.frames("eye_bite_target")) == 1 and cart.row(14).strip() == "ENEMY ANT DEFEATED")
            t.press(["a","up","select"], 3, 150)
            check("sole-worker A+walk+scent", cart.cursor() == [11,10] and cart.tile("ph",11,10) == 255)
        elif case == "scene":
            record["views"] = {}
            poses = [("carrier", []), ("turn", ["right"]), ("back", ["left"]),
                     ("scent", ["select"]), ("scent_ahead", ["down"])]
            for label, keys in poses:
                if keys:
                    t.press(keys)
                attrs, pixels = viewport(cart)
                values = [hashlib.sha256(data).hexdigest() for data in (attrs,pixels)]
                record["views"][label] = values
                for suffix, data in (("attrs",attrs),("patterns",pixels)):
                    (out / (label + "." + suffix)).write_bytes(data)
                check("matching full viewport: " + label, values == GOLD.get(label))
            check("scent and carrier landmarks", cart.tile("ph",10,10) == 255 and
                  cart.cursor() == [9,10] and cart.tile("occ",11,10) == 10)
        check("LCD stays enabled", cart.pyboy.memory[0xff40] & 0x80)
    finally:
        cart.pyboy.stop(save=False)
    return record


CASES = ("food","home","empty","loaded","turn","turn-held","bite","switch","double-a","repeat","exit","priority","chords","scene","tap-turn","tap-walk","tap-scent","opposed-input","repeat-cross-tap","scent-exit-priority","scent-bite-priority","sweep-boundary")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--out", type=Path, default=Path("build/eye-response"))
    parser.add_argument("--case", choices=(*CASES, "no-ray"), action="append")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    cases = []
    for case in args.case or CASES:
        result = run(args.rom, case, args.out)
        print(case, result["failures"] or "PASS", flush=True)
        cases.append(result)
    (args.out / "report.json").write_text(json.dumps(cases, indent=2) + "\n")
    return int(any(r["failures"] for r in cases))


if __name__ == "__main__":
    raise SystemExit(main())
