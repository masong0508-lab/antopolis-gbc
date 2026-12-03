# World generation throughput — GBC

Baseline: `0ef0482923c3eccc0fd49700b1ea88848fad9746`. This pass is limited to deterministic world initialization; no mission, artwork, save data, control, RNG or multiplayer rule change.

For newly generated heights 0..3, only dry 1/3 neighbors require smoothing. Every correction changes 3 to 2, which cannot introduce a new forbidden edge. The first complete right/down scan thus produces exactly the original three-pass result. The original and candidate routines were compiled in a focused native harness: 4,096 maps matched byte for byte. Cell visits fell from 3,072 to 1,024 per generated map. Existing saves bypass terrain generation.

The native fixture deliberately reproduces the old work count before validating the new output. These are operation counts, not physical hardware FPS or elapsed time. All existing regression and emulator checks remain mandatory. Hosted preflight applies the candidate patch and verifies its complete git tree before building and running the existing test suite. Production source is published to main only after those preflight checks pass.
