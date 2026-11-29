# Food guidance and movement throughput
Baseline c019ebdd2c8372c52021c19d2b457992c915215a; all 35 historical PRs are represented on main, with green main build and PyBoy.
- Preserve exact ANT EYE first-leg rule, movement corner clearance, direct pickup preference, north/west/east/south tie order, blocked-food indication and all proximity bands. Read the origin/destination height once; reuse row distance and traverse direct row pointers; skip only rows that cannot improve an already legal candidate.
- Native differential test checks 12,000 legal and blocked world snapshots plus 3,600 terrain-leg combinations against frozen previous behavior; retain existing navigation, occupancy, pixel packing, save and emulator regressions.
- Keep current graphics and bank layout; no new RAM buffers or save changes. Do not report hardware FPS without measurement.
