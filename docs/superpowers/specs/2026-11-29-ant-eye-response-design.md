# ANT EYE response and short detours

Continue the owner's delegated improvement pass on main from
`12102ac25dfa9beec223b6b92ad7524ed4dba36d`, retaining content and compatible saves.
The following are builder choices under that standing request.

## Evidence and goals

Actual-ROM probes show a cliff berry one tile east of a height-one worker at
(10,10) incorrectly guiding north although only the southern height-two ramp
at (11,11) reaches it. The home guide makes the mirrored descent error.
The valid three-step home route delivered stock/mana/approval 1/12/51 from
0/11/50. A sole-worker A press also repeated 20 rays, 20 packs and 240 viewport
attribute writes without changing the scene. A B pulse during emulated frames
5–7 after a short turn was missed, while the same pulse after settling killed
the enemy. The old sweep polled at frames 1,9,16,...72 in that fixture.

Improve truthful local guidance and controller response, and eliminate unchanged
scene work. Retain the renderer, artwork, complete sweeps and bank safety.

## Approaches

Selected: prove arrival for blocked adjacent cardinal goals; retain button edges
at safe fixed-code boundaries during the existing two-column render slice;
upload the existing attribute column in one rectangular GBDK call; skip a
same-worker switch. This preserves the current held-direction repeat schedule.

One-column slices would poll more often but add synchronization intervals and
still cannot capture a press released entirely within a column. A renderer or
interrupt rewrite creates broader banking/audio risk. Neither is selected.

## Guidance

For an adjacent blocked cardinal goal, inspect the two perpendicular sides in
existing order. Require a legal sidestep, then either an actual legal diagonal
step from that side into the target or two legal cardinal legs via the ramp.
Diagonal clearance is evaluated from its real origin. Reject a side that only
has a legal first two legs. Food may then consider another berry; home displays
`HOME: CHECK MAP` if neither side proves arrival. Keep direct pickups, tie order,
farther-goal policy and distance bands. This remains local guidance, not global
pathfinding. Cover mirrored ascent/descent and all four orientations.

## Input and rendering

Keep the existing two-column slice and captured pose. In fixed code, sample the
joypad after ray marching, after packing, and after uploads, with interrupts
enabled. Accumulate rising A/B/START edges until the normal input handler runs.
Handle START first, then A before B, preserving the existing chord order.
Coalesce repeated edges within a slice; this is not an event-history queue.
Directions and SELECT use the newest held level, preserving continuous repeat
phase, release and scent semantics. Preserve entry-held START suppression and
do not execute gameplay inside a banked render worker. Use local state/pointers
where possible; at most four new transient WRAM bytes are acceptable.
The last handled SELECT level must remain distinct from the latest sampled
action level, so phase polls cannot hide its HUD transition. Poll once on idle
and diagnostic no-ray iterations too.

Replace the 12 scalar attribute calls per ray column with
`set_win_tiles(c, VY0, 1, VR, tbuf + 504)` while VBK_ATTRIBUTES is selected.
The 240 attribute bytes and all 240 tile patterns remain identical for the same
completed view. Keep both bank guards and their interrupt opportunity.
VRAM bank 1 also holds the viewport tile patterns: leave it selected through
both attribute and pattern upload, restoring the previous tile-bank selection
at the end of the slice as before.

When A finds only the current eligible worker, show `NO OTHER WORKER` through
the existing HUD notice mechanism and do not rerun occupancy, navigation or the
viewport. Continue processing A+movement/bite/scent in existing order. A genuine
worker switch still resolves food/delivery and updates camera/guide. Existing
wet/dead/queen exclusion remains intact.

## Constraints and proof

Retain 64KiB ROM, fixed CODE <=0x8000, at least 128 bytes between HOME end and
fixed CODE, and every switchable bank within 16KiB. Preserve all assets, world
arrays, save fields/offsets, classic/multiplayer simulation and RNG behavior.
Keep handshake 5E/A3 because this pass affects solo ANT EYE only. No new
framebuffer or world-sized buffer. Report actual transient memory/code changes.

Use native local-route cases and actual-ROM saved-world scenarios for detour
pickup/delivery, unchanged-worker work counts, short A/B/START input, and
existing chords. Compare settled viewport patterns/attributes against the
baseline at identical poses. Quantify API-call reductions separately from
emulated response latency. Run native/UI/art suites, build and bank checks,
all six normal emulator suites, review, main publication and exact-commit CI.
Physical-hardware timing is outside the measured claims.
