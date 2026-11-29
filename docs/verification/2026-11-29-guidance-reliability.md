# GBC guidance and colony reliability verification

Implemented locally on main at `4d6f6895b4492ea76fa3cd6058209ab4fbaa48a6`, directly above `64315c37d41d7dea5c1a63610b919c84b7bb0a99`. The root agent owns remote publication and exact-commit CI verification.

## Reproductions and corrections

1. **Food guidance.** Compiled the new native fixture against the original bank-3 header. The first assertion failed at `eye_food_bearing(terrain, berries, 8, 8) == 0x94u`. The audit identified the actual bad return as 0x98, north toward an isolated cliff berry. The fixed scan now tries actual incoming movement from up to eight neighboring origins, only after a dry berry can improve the best distance and has a legal first leg. Direct and underfoot pickups still return early. The fixture now gives south for the accessible alternative, 0x40 for the cliff alone, and north when a height-two ramp is available. The two opposite corner fixtures each reject a high surround and allow the sole asymmetric diagonal ingress. Earlier accessible-detour assertions retain their original expected bearings and now have a real approach ramp. An independent reference builds a host-only filtered berry map by walking out from every dry origin, preserves blocked-only feedback, and feeds that map to the frozen selection algorithm.
2. **Soldier approach.** The new harness initially failed the real `step_ant` position assertion at `check_approach` with the target roll 0 and alternatives 31. Production now consumes the original candidate draw and score expression before overriding a zero-distance score with 32. Both mirrored colonies take the adjacent intruder in defense and the adjacent queen in siege. Siege checks the fifth draw used by real queen damage after the four movement draws. Non-target tests on either side of the old 28-point tie preserve the candidate order and noise, and a dry cliff target consumes no candidate draw. The harness uses the production terrain predicate. The link handshake advances to 0x5E/0xA3.
3. **Tutorial.** The original map omitted the three static tutorial symbols. An unchanged baseline was rebuilt after exporting those existing bytes alone in a temporary copy. `cmp` against the original baseline ROM succeeded, with SHA-256 `8edf082be4bbfcc30acd234453282c1b977eacd37d805cb8963ea7daae060070`. Both cases use a valid original-format battery, differing in the worker's ground height. Each sets only the launch-lesson byte to 7 during Continue's fade. Ordinary buttons dismiss the real ANT EYE card and attempt entry. The baseline denied the wet worker but had already set bit 16 and advanced from lesson 7 to 8. The dry baseline control passed. With the event moved after worker selection, denial stays on lesson 7 with bit 16 clear after an additional 80 frames. Success leaves lesson 7 active with bit 16 set in ANT EYE; START opens lesson 8, “7/8 THE COLONY”. Baseline case reports are under `../baseline/tutorial-symbols/tutorial-{denied,entry}/report.json`.

## Commands and evidence

Run from the GBC checkout unless indicated. The final native tests, build, UI/art checks and all six emulator commands exited zero.

```sh
cc -std=c99 -Wall -Wextra -Werror -pedantic tools/test_eye_navigation.c -o build/test_eye_navigation
./build/test_eye_navigation
python3 tools/test_colony_defense_source.py
make test
python3 tools/test_ui_copy.py
python3 tools/test_art_integrity.py
make GBDK_HOME=<workspace>/toolchains/gbdk
python3 -u tools/gbc_eye_smoke.py build/empire-ants.gbc --out build/eye-smoke
python3 -u tools/gbc_queen_safety_smoke.py build/empire-ants.gbc --out build/queen-safety
python3 -u tools/gbc_pilot_safety_smoke.py build/empire-ants.gbc --out build/pilot-safety
python3 -u tools/gbc_save_integrity_smoke.py build/empire-ants.gbc --out build/save-integrity
python3 -u tools/gbc_title_help_smoke.py build/empire-ants.gbc --out build/title-help
python3 -u tools/gbc_palette_transition_smoke.py build/empire-ants.gbc --out build/palette-transitions
git diff --check
git diff --cached --check
```

The native suite includes 12,000 bounded world comparisons, 3,600 movement-leg checks, 35,360 packed columns, 8,000 occupancy changes and all existing simulation and UI regressions. Output is in `build/native-guidance.log`. The copy checker validated 10 lesson cards and line widths, and the art checker validated sprite data and animation. PyBoy 2.9.0 ran the six normal workflow suites. Queen safety passed five cases, pilot safety passed 13 cases in 21,416 frames, and save integrity passed seven cases in 7,201 frames. Title/help and cursor controls passed in 2,016 frames. The palette run observed brightness levels 0 through 8 in both title and game. The ANT EYE smoke passed walking, turning, scent, biting and repeat map transitions. Each output directory contains its JSON report.

## Verified link layout

GBDK 4.6.0. Boundaries below are end-exclusive. Per-bank sizes in the table are linked area sizes.

| Area | Baseline | Final | Difference |
| --- | --- | --- | --- |
| HOME | 0x0200–0x03DE | 0x0200–0x03DE | 0 |
| Gap from HOME end to CODE | 226 bytes | 226 bytes | 0 |
| Fixed CODE | 0x04C0–0x7CB1 | 0x04C0–0x7CBC | +11 bytes |
| Fixed bytes left through 0x8000 | 847 | 836 | −11 |
| Bank 2 CODE | 2,263 bytes | 2,263 bytes | 0 |
| Bank 3 CODE | 15,121 bytes | 15,253 bytes | +132 |
| Bank 3 free | 1,263 bytes | 1,131 bytes | −132 |
| DATA | 0xC0A0–0xD801 | 0xC0A0–0xD801 | 0 |
| BSS | 0 bytes | 0 bytes | 0 |

All 20 previously visible WRAM map symbols retain their addresses. Newly visible existing bytes are tut at 0xD183, tev at 0xD184 and tutor at 0xD185. Comparing baseline, symbol-export-only and final map layouts showed no new data region. The CI fixed-bank constraints passed, including the 128-byte minimum HOME reservation. The last non-padding byte plus one in each final ROM bank, relative to that bank, is 16,384 / 15,548 / 2,262 / 15,253. The linked bank-2 size includes its trailing zero byte.

Final cartridge is 65,536 bytes, four banks, cartridge header type/ROM size/RAM size 1B/01/02. ROM SHA-256 `06d64b1119e7cc55aba065df3c82470eb2570421466045dd554f041dcad76a02`; map SHA-256 `c59a71a1494ef3d647efdf7c0160c00a39f1a81e521868f4481e719633ee5016`.

GBDK emitted the same 16 warnings on the baseline and candidate: eleven logo hardware-register macro redefinitions, three existing implicit-conversion warnings, and two existing pointer/index warnings. The message lists were compared after removing source line numbers; all matched. The final build log is `build/compiler-guidance.log`. There was no bank overflow or excess initializer diagnostic.

## Self-review and limits

The changes reuse existing state. The new navigation helper is in bank 3, and its automatic variables are bounded. Direction lookup is eight distinct legal facings; wrapping an off-map coordinate to uint8_t is followed by a bounds check before accessing the map. Candidate ordering, proximity bands and the dry-food-seen bit are preserved. Soldier scoring changes only for a reachable target and follow-up combat continues to use its own draw. README and multiplayer instructions document the new handshake and player behavior. The production tutorial exposes existing state for ROM verification; the emulator never patches world terrain, workers, event bits or active lesson.

Eligibility proves a permissible entrance, not full path connectivity. No physical GBC frame-rate or two-console link-cable timing was measured. The shared simulation change requires matching updated ROMs. The working tree contained the root-owned baseline compiler log when the implementation commit was made. It was excluded from the commit.
