# Guidance, soldier approach and tutorial reliability

## Intent and authorization

Continue the owner's requested improvements directly on main. Baseline is
`64315c37d41d7dea5c1a63610b919c84b7bb0a99`. All 36 retained development branches
are represented on main; 17 divergent tips match historical main trees exactly.

## Observed problems and approach

ANT EYE can prefer an isolated cliff berry over reachable fruit because the
candidate scan proves only the first walking leg. Reject a candidate when no
neighbor can legally enter its tile, using the real cardinal and diagonal
movement rules with the neighbor as origin. Apply the bounded check only to
candidates that survive distance and first-leg filtering. Preserve underfoot and
direct pickups, stable scan ties, proximity bands and blocked-food feedback.
This is a necessary entry check, not a complete connectivity guarantee.

Soldiers score an adjacent target at 0..31 but an away step can score -28..3.
Consume the original RNG draw, then assign score 32 to a legal distance-zero
target; retain every other score and RNG call. This makes an immediately reachable
intruder or enemy queen take priority without rewriting colony behavior.

Record the existing ANT EYE tutorial event only after selecting a dry living
black worker. A NO WORKER denial must not complete the lesson.

Alternatives considered: full route searches require more time/workspace and
change guidance semantics; eliminating movement randomness changes colony
personality; ignoring the failed entry leaves an unearned tutorial completion.
The chosen corrections are bounded and reuse current state.

## Constraints and verification

Preserve all current content, save bytes, world storage and controls. Retain the
fixed bank and HOME layout; measure the linked ROM. Bank-3 guidance adds no world
buffer. Update LINK_HELLO/ACK from 5D/A4 to 5E/A3 for corrected soldier behavior.
Use production-native regressions for all three faults, and actual PyBoy denied
and successful tutorial entry. Retain UI/art, save, palette and normal ANT EYE
smoke checks. Do not claim physical-hardware speed or full path connectivity.
