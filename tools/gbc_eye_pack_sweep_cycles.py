#!/usr/bin/env python3
"""Compare matched actual-ROM ANT.EYE sweeps using PyBoy guest cycles."""
import argparse
import json
from pathlib import Path

import gbc_eye_entry_smoke as entry
from gbc_eye_response_smoke import Trace

class SweepTrace(Trace):
    last = None

    def __init__(self,*args):
        super().__init__(*args)
        self.starts, self.packs, self.commits = [], [], []
        SweepTrace.last = self

    def hook(self, name):
        super().hook(name)
        clock = self.cart.pyboy._cycles()
        if name == "view_col":
            self.starts.append(clock)
        elif name == "eye_pack_column":
            self.packs.append(clock)
        elif name == "set_win_tiles" and len(self.commits) < len(self.packs):
            self.commits.append(clock)


def measure(rom, out, scene):
    out.mkdir(parents=True, exist_ok=True)
    saved = entry.Trace
    entry.Trace = SweepTrace
    try:
        data = entry.capture(rom, out, scene)
    finally:
        entry.Trace = saved
    t = SweepTrace.last
    assert len(t.starts) == len(t.packs) == len(t.commits) == len(t.rays) == 20
    assert all(a < b < c for a,b,c in zip(t.starts,t.packs,t.commits))
    return data, t

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("baseline","candidate","output"):
        p.add_argument(k,type=Path)
    p.add_argument("--expect-faster-packing", action="store_true")
    a=p.parse_args()
    report={}
    for scene in ("scene","food","home"):
        before, b=measure(a.baseline.resolve(),a.output / scene / "baseline",scene)
        after, c=measure(a.candidate.resolve(),a.output / scene / "candidate",scene)
        assert b.rays == c.rays
        assert all(before[k] == after[k] for k in ("tilemap","palette","viewport","hud")),scene
        report[scene]={
            "first_to_last_ray_frames":[before["sweep_frames"],after["sweep_frames"]],
            "first_ray_to_last_pack_commit_guest_cycles":[t.commits[-1]-t.starts[0] for t in (b,c)],
            "20_ray_to_pack_intervals_guest_cycles":[sum(f-s for s,f in zip(t.starts,t.packs)) for t in (b,c)],
            "20_ray_to_commit_intervals_guest_cycles":[sum(f-s for s,f in zip(t.starts,t.commits)) for t in (b,c)],
            "20_pack_to_commit_intervals_guest_cycles":[sum(f-s for s,f in zip(t.packs,t.commits)) for t in (b,c)],
            "poses_equal": True, "viewport_equal": True,
        }
    print(json.dumps(report,indent=2))
    if a.expect_faster_packing:
        assert all(
            after < before
            for row in report.values()
            for before, after in [row["20_pack_to_commit_intervals_guest_cycles"]]
        ), "packing did not improve every scene"
    (a.output / "report.json").write_text(json.dumps(report,indent=2)+"\n")

if __name__ == "__main__":
    main()
