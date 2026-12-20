#!/usr/bin/env python3
"""Compare actual title output against BIP14 at both animation phases."""
import argparse
import io
from pathlib import Path

from pyboy import PyBoy

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('baseline', type=Path)
p.add_argument('candidate', type=Path)
a = p.parse_args()
pairs = [PyBoy(str(rom), ram_file=io.BytesIO(b'\xff' * 8192),
               window='null', cgb=True, sound_volume=0)
         for rom in (a.baseline, a.candidate)]
try:
    for gb in pairs:
        gb.set_emulation_speed(0)
        gb.tick(680, True, False)
        gb.button_press('start')
        gb.tick(3, True, False)
        gb.button_release('start')
        gb.tick(296, True, False)
    visible_phases = set()
    identical = 0
    early = []
    star_regions = ((139, 41, 1, 2), (123, 57, 1, 2), (144, 64, 8, 8))
    import numpy as np
    pending = None
    for i in range(192):
        for gb in pairs:
            gb.tick(1, True, False)
        # No game state writes: the known star's tile reveals both live phases.
        by = [gb.memory[0x9C06] for gb in pairs]
        assert by[0] == by[1], (i, by)
        if by[0] in (189, 190):
            visible_phases.add(by[0])
        bd, cd = (gb.screen.ndarray for gb in pairs)
        if pending is not None:
            for x,y,w,h in star_regions:
                assert np.array_equal(cd[y:y+h,x:x+w],pending[y:y+h,x:x+w]), i
            pending = None
        if np.array_equal(bd, cd):
            identical += 1
        else:
            assert i % 32 == 30, ("non-transition difference", i)
            yy, xx = np.where(np.any(bd != cd, axis=2))
            assert all(any(x0 <= x < x0+w and y0 <= y < y0+h
                           for x0,y0,w,h in star_regions) or (72 <= y <= 79 and 32 <= x < 120)
                       for x,y in zip(xx, yy)), (i, xx, yy)
            pending = cd.copy()
            early.append(i)
    assert visible_phases == {189, 190}, visible_phases
    assert identical == 186 and len(early) == 6, (identical, early)
    print("PyBoy: 186 identical full frames; 6 transitions show the new lower stars "
          "one frame earlier and converge on the next refresh")
finally:
    for gb in pairs:
        gb.stop(save=False)
