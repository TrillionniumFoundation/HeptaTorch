# Complete af72 total-scalar source reduction

This package contains an actual source-only derivation of the fixed af72 source. It folds 110 total integer expressions and removes 71 now-unused constants in 69 functions and 26 units. All 4,524 functions, 44,594 blocks, function/block parameters, imports, exports, calls, memory operations, potentially trapping operations and control edges remain. Instructions change from 210,300 to 210,229. All 14 original limits are unchanged.

The new runtime is 15,729,941 bytes / SHA-256 9c943e5a5954ca77aa0079dcfa048185b31271b9f9bf683a99fe18ac9e9e4adc. Its profile is 55,787 bytes / f5f1f242202d1d86ab011917239d37c9b613e25eac43a7d234267c576919f0c7. The fixed original runtime is 15,733,074 bytes / af72a8f9e8ce33239852cba3a1bc1c41428a5e4c12f1349006a90b51807de129; its original profile is 49,864 bytes / 3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d.

## Proof and real results

The optimizer proposes changes. The separate checker does not import it. The checker parses full bodies with the fixed original 7,092-byte VM parser, evaluates all-constant folds with the original VM opcode implementation, and uses finite unsigned-ring/bit-vector/Boolean identities for the remaining folds. Floating comparisons, checked operations, shifts, division, memory, calls and unproved attributes are excluded.

Every deleted SSA result is followed forward. All consumers must be other deleted total operations. Every retained operation and terminal keeps its complete text and resolved operand identities. The proof concerns typed HIA values, effects and traps; instrumentation step counts and artificial VM step-limit outcomes are excluded.

| Actual stage | Total child CPU | Wall | Result |
| --- | ---: | ---: | --- |
| First fixtures | 0.094035 s | 0.095163 s | FAIL: expected refusal code differed from the earlier actual rejection |
| Corrected fixtures | 0.097500 s | 0.099010 s | PASS: 11 cases, 25 original-VM observations, 14 updated-pin semantic refusals |
| Whole source construction | 16.674850 s | 17.190376 s | PASS: exact113 files, original64 gate and complete byte inverses |
| Independent restoration | 4.378188 s | 5.502697 s | PASS: independent semantic replay and identical complete113 output |
| Transport inverse | 0.639244 s | 0.702066 s | PASS: all eight carriers, complete zlib and strict decoded EOF |

The source construction/restoration used 60 CPU seconds, 90 wall seconds, 2 GiB RLIMIT_AS and nice 19. Actual child wait CPU was checked. Fixtures and transport used 10/15 seconds and 256 MiB. These are separate source-component gates. The portable 9d-to-c9a original 10-second gate and its session 11116 UNKNOWN are not relabeled.

The first failure, one-line fixture expectation correction, all requests, complete streams and actual terminals are retained. The source controllers started no native process.

## Complete recovery

The 3,770,655-byte relation (SHA-256 d01599a5ff033c3ee2868401465cc38e04c6cae07609b98b002979bb99e58787) contains every changed before/intermediate/after function, independent proofs, all4,524 body pins, all64 unit inverse records and the complete runtime inverse. Its exact497,216-byte zlib is carried by eight fully pinned canonical JSON parts.

The new runtime and 26 changed units are represented reversibly by this relation plus the fixed parent package. They are not claimed to have been separately uploaded as raw Git bodies. COMPLETE113_SOURCE_INDEX.json records every original and new complete file pin.

1. Run controls/RESTORE_RELATION_TRANSPORT.py --root <this-directory> --output <new-evidence-directory>.
2. Run controls/RESTORE_FIXED_CANDIDATE.py --parent <exact-original-af72-package> --evidence <new-evidence-directory> --checker <this-directory>/controls/CHECK_TOTAL_CONSTANTS_RELATION.py --vm <this-directory>/basis/ORIGINAL_SOURCE_VM.py --graph <this-directory>/basis/FORWARD_TOTAL_SCALAR_CHECK.py --output <new-output-directory>.
3. The exact restored113 package is <new-output-directory>/package.

basis/PARENT_AF72_COMPLETE_RELATION.json is the independently whole-read 780,067-byte c9a-to-af72 relation, Git7fe8fdda1520d51a898bae6560b152938bb5ec95 / SHA-256675a6daa70dd9d7bafd49df17c2f2372a09a07dd6aa7feb033ad6db16edee81f. It includes full runtime edits and complete unit/manifest/profile inverses. The original af72 and later portable profile identities remain separate. This does not claim the separate parent31-part ZIP was fully archived.

## Qualification boundary

The source-origin index stays null. Full SOURCE/Core/native authority in this source delivery stays false or null. Native image headroom must be measured through a separately named original65 run. The owner has subsequently reported that the new9c943e native build passes but the allocated image remains16,777,216 bytes, so image headroom is still open; its original native evidence is owned and preserved separately. Further source reduction must retain the same limits and be admitted under a new identity.
