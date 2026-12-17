# Explicit legacy coexistence: 2,492-function HIA source checkpoint

This completed source change introduces explicit private family **225** with opcode **60028**, version **1**. Its canonical activation record is `[60028, 1, 1, 225, 0, 0, 0, 0]` in an otherwise standalone 96-byte request. Activation requires a fully valid, unused Owner. Historical family 224 remains allocated to cross-family Add2281.

## Source changes

The parent contains 2,487 functions and has SHA-256 `b6543b6043f44b97b71e84083157fb29efaece0cbc5125161828adf0442ff304`. The candidate contains 2,492 functions, is 7,757,912 bytes, and has SHA-256 `af6ddda6f3773eb80327f56ac06f56ff83d754f3b84e3f3c63bfc887a30762fd`.

All 2,484 unaffected parent function bodies remain byte-identical. The three receiving functions are `entry`, `command`, and `state_header`; five complete `coexist60028_*` helpers implement fresh-state checks, exact record validation, scoped routing, activation, and reply emission. Complete derivations and inverse positions are retained in the checkpoint and root review.

This addresses the source cause of the original typed3104 case12 refusal: an unactivated session selected family220 before a later legacy218 request selected family217. Explicit family225 permits the declared legacy221/218 and cross2300 operations while retaining their complete per-descriptor validators. Unactivated sessions retain their full previous classifier behavior. Repeated activation, nonfresh Owners, malformed activation records, and excluded active-family operations refuse through the original transaction path.

## Completed checks

The root independently checked the entire source forward and inverse derivation, all original function bodies, and the eight modified/new functions' typed control-flow graphs: 71 blocks, 332 instructions, 94 edges, and 61 named call occurrences. The complete supplied source model was rerun for all ten phases, reproducing all **109,322** checks, including old routing, active routing, full-state freshness, activation record fields, and output boundaries.

The source partition analysis records 44 units within the existing limits. Native compiler/linker execution is still required. The short-output source model explicitly models the Owner discard rule; actual `owners.step` return ownership, complete Owner bytes, and pointer rollback require the separate native boundary companion.

## Current qualification

This directory is a **source checkpoint**. No compiler, native runtime, or Torch execution is credited to this candidate by this commit. The original guarded2487 typed3104 failure remains recorded as a failure. The production numerical matrix and native boundary checks are being prepared against this exact candidate. Public default-runtime selection and full-PyTorch qualification are unchanged.

Files:

- `candidate2492.hepta`: complete HIA aggregate.
- `source-model-checkpoint.json`: complete source derivation, changed/new functions, model implementation, controls, and static partition records.
- `root-complete-source-review.json`: independent whole-source inverse, function census, typed CFG checks, and complete rerun reports.
