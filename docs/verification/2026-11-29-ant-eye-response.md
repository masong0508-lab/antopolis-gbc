# GBC ANT EYE response verification

Implementation `5dfedcad41edb1a532fcd5bfcadc89d133b61486` on local main,
tested against `12102ac25dfa9beec223b6b92ad7524ed4dba36d`. The 65,536-byte
cartridge passed the full native suite, UI and art checks, all six existing
PyBoy suites, and all 14 response scenarios. A separate no-ray build passed
the idle and diagnostic input scenario. Measurements use GBDK 4.6.0 and
PyBoy 2.9.0 in CGB mode.

## Adjacent cliff guidance

On height-one ground the pilot at (10,10) sees a height-three berry at (11,10).
Only (11,11) has a height-two ramp. The original cartridge showed
`FOOD: NORTH NEAR`. The updated cartridge showed `FOOD: SOUTH NEAR`.
Walking south, east and north removed the berry, cleared the old occupancy
cell, displayed `FOOD PICKED UP` and left a carrying worker (occupancy 9).
On the mirrored descent from (3,26) to the nest at (4,26), `DETOUR: NORTH`
became `DETOUR: SOUTH`. The same walk delivered the food, unloaded the
worker and kept the queen visible on the home tile (occupancy 3). An ordinary
pause-menu save changed stock, mana and approval from 0/11/50 to 1/12/51
and passed its original checksum.

The native test uses literal expected first steps for four goal orientations,
both height transitions, two-sided ties, diagonal-only arrivals, corner
clearance, remote-only entrances, alternate food, water and map borders.
The native route and notice tests both failed on the baseline before the
fix. The existing 12,000 randomized scan comparisons run outside the changed
blocked-adjacent policy. All 3,600 movement-leg comparisons, 35,360 column
packing comparisons and 4,753 span tests passed.

## Buttons and rendering work

The original-format battery fixtures load via the real Continue screen. The
hook counts below cover complete actions after settling. In the stationary
test a prior missed bite already occupies the HUD. An A press lasts 90 frames,
followed by 150 released frames. A second press after release shows one new
notice. The button retains its sound acknowledgement.

| Action | Original cartridge | Updated cartridge |
| --- | --- | --- |
| Stationary A, empty worker | 20 rays, 20 packs, 1 food scan, 1 occupancy update, 284 scalar window calls | 0 rays, packs, scans or occupancy updates. 1 notice, 20 HUD writes |
| Stationary A, loaded worker | 20 rays, 20 packs, 0 food scans, 1 occupancy update, 284 scalar window calls | 0 rays, packs, scans or occupancy updates. 1 notice, 20 HUD writes |
| A held 18 frames during an actual turn | 40 rays, 40 packs, 40 pattern calls, 1 occupancy update | 20 rays, 20 packs, 20 pattern calls, 0 occupancy updates, 1 notice |
| Viewport attributes per complete sweep | 240 scalar API calls | 20 rectangular API calls, each writing 12 bytes |

On the mixed-terrain combat fixture RIGHT was down on relative frames 1–2
and B on frames 5–7. The original sampled on frames
`1,9,16,23,30,37,44,51,58,65,72`, missed the tap and left the enemy alive.
Its first rays were on frames 2,6,9,13 and its first packs on 3,7,10,14.
The updated cartridge sampled on `1,3,5,6,7,9,9,11,13,14,15,17,17,18`
through frame 18. It dispatched the bite and refreshed the target cell on
frame 9, then formatted `ENEMY ANT DEFEATED` on frame 10. The first four
rays ran on frames 2,6,10,14 and packs on 3,7,11,15. Frame 9 includes two
distinct samples. The ROM's VBlank counter advanced 40 versus 59 between
frames 1 and 72. The updated trace includes a second sweep after combat
changes the scene. These are emulator measurements of the stated fixture.
A pulse confined entirely between samples can still be missed.

An A pulse on frames 5–7 switched to the other worker on frame 9. Every
one of the first 20 ray calls received the old captured pose, followed by
20 from the new worker. Two A rises at frames 3 and 6 coalesced into one
switch. START on frames 5–7 restored the map window on frame 13. With
START+A+B it returned on frame 14 without an ANT EYE occupancy or bite
call. The original missed those short A and START inputs. Holding RIGHT
produced turns after 0, 16 and 24 rendered rays, corresponding to handled
intervals 0, 8 and 12 on both cartridges. All three captured angles completed
20-column sweeps. The isolated held-button tests exercised release and
repress. The existing pilot suite passed its 13 cases and 52 checks, including
entry-held START/SELECT, held scent, restored controls after release, worker
switch with walk/bite/scent, submerged workers, tutorial and save continuity.

## Pixel and bank checks

For five poses, the smoke reads the LCD's 240 selected tile IDs, 240 palette
attributes and all 3,840 referenced pattern bytes. Each attribute selects
VRAM bank 1. Hooks observed bank 1 for all 20 rectangle calls and all 20
pattern uploads of a turn. The scalar HUD writes used bank 0. A separate
byte-for-byte comparison of each output file with the frozen cartridge
passed. The `scent_ahead` view included land, water, carrier, scent and sky
palette attributes (163, 6, 3, 8 and 60 tiles respectively). The patterns
include the three-row antenna overlay. Full SHA-256 values are in the smoke's
`GOLD` table. The baseline also passes the stored viewport hashes.

| Pose | Attribute SHA-256 prefix | Pattern SHA-256 prefix |
| --- | --- | --- |
| Facing the carrier | 126390a2ad4fa939 | 2057eae450881c72 |
| Turned one angle | acb6f4c6e4b724e1 | 577e08b3ebfa5b0c |
| Turned back | 126390a2ad4fa939 | 2057eae450881c72 |
| Scent beneath pilot | 126390a2ad4fa939 | 2057eae450881c72 |
| Scent ahead after backing up | 0a2ced1aeefe48f2 | 43b16f52a5d20d72 |

| Link or memory measure | Original | Updated |
| --- | ---: | ---: |
| ROM size and cartridge type/ROM/RAM header | 65,536, 1B/01/02 | 65,536, 1B/01/02 |
| HOME, exclusive end | 0200–03DE | 0200–0452 |
| HOME-to-CODE reserve | 226 | 142 |
| Fixed CODE, exclusive end | 04C0–7CBC | 04E0–7D28 |
| Fixed CODE length / bytes remaining | 30,716 / 836 | 30,792 / 728 |
| ROM2 linked bytes / remaining | 2,263 / 14,121 | 2,263 / 14,121 |
| ROM3 linked bytes / remaining | 15,253 / 1,131 | 15,610 / 774 |
| DATA / INITIALIZED / HRAM bytes | 5,985 / 10 / 19 | 5,985 / 11 / 19 |

GBDK's rectangular tile routine added 116 HOME bytes. Moving the fixed CODE
start by 32 bytes restored the required 128-byte minimum reserve. The fixed
32 KiB mapping and each 16 KiB switchable bank fit. The additional byte of
INITIALIZED storage is GBDK's zero-valued map tile offset at D80B.
The game reuses existing scratch bytes 516–518 for sampled keys, pending
edges and last handled levels. It uses bytes 504–515 for the attribute column.
The generated `eye` local stack frame grew from 20 to 21 bytes. The
`view_cols` local frame stayed at 3 bytes and its input pointer adds two
argument bytes. The sampling helper has no allocated local stack frame.
Both guarded rendering calls retain their interrupt-enable boundary. The
adjacent-detour assembly calls only the near movement predicate in ROM3.
The original battery offsets, link constants 5E/A3 and shared simulation
source are preserved.

| File | SHA-256 |
| --- | --- |
| Baseline ROM | `06d64b1119e7cc55aba065df3c82470eb2570421466045dd554f041dcad76a02` |
| Baseline map | `c59a71a1494ef3d647efdf7c0160c00a39f1a81e521868f4481e719633ee5016` |
| Updated ROM | `9630986488ca62bfdf9ab27467b02d6ddf3b859ccd6ac699231ac4453288830b` |
| Updated map | `8ca9d8030373a86cd8401e581bee447469f1ebe92e6229e9d96d94b4f94a2e4c` |
| Updated .noi | `a07358b313cae4568f347e81816922d7c85ed18c9790755f533d1ca1f8dbf9f4` |
| No-ray diagnostic ROM | `396e80cdd76e716c02058bd718325306b81f814403e56c7910f10d5086464cb3` |

## Reproduction

Commands run from the GBC checkout. The shipping build and all seven
normal-ROM commands exited zero. The existing suites covered 2D/3D
transitions, five queen-safety cases, 13 pilot cases, seven save cases,
six title/help checks and all nine brightness levels during palette fades.

```sh
make test
python3 tools/test_ui_copy.py
python3 tools/test_art_integrity.py
make GBDK_HOME=../toolchains/gbdk >build/response-build.log 2>&1
for suite in eye queen_safety pilot_safety save_integrity title_help palette_transition eye_response
do
  python3 -u tools/gbc_${suite}_smoke.py build/empire-ants.gbc --out build/final-${suite} || exit 1
done
mkdir -p build/response-final-diag
../toolchains/gbdk/bin/lcc -DEYE_DIAG_NO_RAY -Wl-b_HOME=0x0200 -Wl-b_CODE=0x04E0 \
  -Wf--opt-code-size -Wl-m -Wl-j -Wm-yc -Wm-yt0x1B -Wm-ya1 -Wm-yo4 -Wm-ynEMPIRE-ANTS \
  -o build/response-final-diag/empire-ants.gbc src/*.c
python3 -u tools/gbc_eye_response_smoke.py build/response-final-diag/empire-ants.gbc \
  --case no-ray --out build/response-final-diag
git diff --check
git diff --cached --check
```

The no-ray case observed the turn and continued polling while scheduled
columns were omitted. It also measured one idle poll per emulated frame.
The normal and original builds both emitted the same 16 warning lines,
including 11 logo-register redefinitions, three constant conversions and
two existing array-index/pointer warnings.

The first regressions ran before changing production. The final harness was
also replayed on the original with these commands. The archived source build
matched the frozen ROM byte for byte. The final replay intentionally exited 1
with failures in 11 of 14 cases. The repeat, sole-worker chord and viewport
controls passed. Both ROMs used original-format checksummed save inputs.
The original exploration trace is in the workspace's
`../gbc-continuation-probes/probe.py`, `probe.log` and `latency.log`.

```sh
mkdir -p build/frozen-source
git archive 12102ac Makefile src | tar -x -C build/frozen-source
make -C build/frozen-source GBDK_HOME="$PWD/../toolchains/gbdk" >build/response-baseline-build.log 2>&1
cmp build/frozen-source/build/empire-ants.gbc ../continuation-baseline/gbc/empire-ants.gbc
python3 -u tools/gbc_eye_response_smoke.py build/frozen-source/build/empire-ants.gbc --out build/final-response-baseline
diff -u <(rg 'warning' build/response-baseline-build.log) <(rg 'warning' build/response-build.log)
for view in carrier turn back scent scent_ahead
do
  for part in attrs patterns
  do
    cmp build/final-response-baseline/$view.$part build/final-eye_response/$view.$part || exit 1
  done
done
```

Self-review covered the sidestep and diagonal origins, water and boundary
checks, same-worker chords, simultaneous START priority, cleared pending
edges, held SELECT transitions, complete pose capture, VRAM bank restoration,
and the source boundary around solo ANT EYE. Physical-hardware frame rate
and latency were not measured. The release owner handles independent review,
publication and hosted CI for the final commit.

## Final-review harness follow-up

Starting at `8b1c40835f54b7193fac232ae2e0268e6e2c0eb8`, the response
harness validates the selected case's measurement symbols before it
registers hooks. The no-ray case allows the ray, pack and rectangular
window symbols to be absent and registers those hooks whenever
available. It still requires the polling, HUD and scene-update hooks
and the heading symbol. The archived original-ROM replay above used
the earlier harness. Original symbol maps can lack hooks that the
current full response suite requires.

The shipping run exited 0 with `food PASS`, `home PASS`, `empty PASS`,
`loaded PASS`, `turn PASS`, `turn-held PASS`, `bite PASS`,
`switch PASS`, `double-a PASS`, `repeat PASS`, `exit PASS`,
`priority PASS`, `chords PASS` and `scene PASS`. The no-ray run
printed `no-ray PASS`. Both report comparisons exited 0.

```sh
python3 -u tools/gbc_eye_response_smoke.py build/empire-ants.gbc --out /tmp/ant2-eye-final/shipping
cmp build/final-eye_response/report.json /tmp/ant2-eye-final/shipping/report.json
python3 -u tools/gbc_eye_response_smoke.py build/response-final-diag/empire-ants.gbc --case no-ray --out /tmp/ant2-eye-final/no-ray
cmp build/response-final-diag/report.json /tmp/ant2-eye-final/no-ray/report.json
```

This probe kept the shipping ROM and map and removed one symbol from
the copy of its NOI. The earlier harness printed `empty PASS` and
exited 0 even though the food-scan count could no longer be measured.

```sh
mkdir -p /tmp/ant2-eye-final/missing
cp build/empire-ants.{gbc,map} /tmp/ant2-eye-final/missing/
sed '/^DEF _eye_food_hint /d' build/empire-ants.noi >/tmp/ant2-eye-final/missing/empire-ants.noi
python3 -u tools/gbc_eye_response_smoke.py /tmp/ant2-eye-final/missing/empire-ants.gbc --case empty --out /tmp/ant2-eye-final/missing-before
```

With the validation in place, the same case exited 1 with
`RuntimeError: empty: missing required symbols in /tmp/ant2-eye-final/missing/empire-ants.noi: _eye_food_hint`.
The `scene` case using that copy printed `scene PASS` and exited 0.
The diagnostic ROM with all three optional entries removed printed
`no-ray PASS` and produced the same report as the unmodified diagnostic
symbol file.

```sh
python3 -u tools/gbc_eye_response_smoke.py /tmp/ant2-eye-final/missing/empire-ants.gbc --case empty --out /tmp/ant2-eye-final/missing-after
python3 -u tools/gbc_eye_response_smoke.py /tmp/ant2-eye-final/missing/empire-ants.gbc --case scene --out /tmp/ant2-eye-final/unrelated
mkdir -p /tmp/ant2-eye-final/no-ray-stripped
cp build/response-final-diag/empire-ants.{gbc,map} /tmp/ant2-eye-final/no-ray-stripped/
sed -E '/^DEF _(view_col|eye_pack_column|set_win_tiles) /d' build/response-final-diag/empire-ants.noi >/tmp/ant2-eye-final/no-ray-stripped/empire-ants.noi
python3 -u tools/gbc_eye_response_smoke.py /tmp/ant2-eye-final/no-ray-stripped/empire-ants.gbc --case no-ray --out /tmp/ant2-eye-final/no-ray-stripped
cmp /tmp/ant2-eye-final/no-ray/report.json /tmp/ant2-eye-final/no-ray-stripped/report.json
```

PyBoy printed its SDL2 binary notice on launch. The staged whitespace
check exited 0. This follow-up changed the harness and documentation
and reused the earlier builds. The recorded comparison of 16 compiler
warning lines still applies.
