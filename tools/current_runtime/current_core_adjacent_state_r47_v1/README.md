# Exact adjacent immutable Core state reuse

The source-relation preparation function now finishes its complete original 75-step inverse and 75-step replay under the unchanged **15 CPU seconds / 30 wall seconds / 512 MiB** standalone control budget. Actual job `1a2c1640ebe-49c7-14b62` exited 0 without timeout. Whole-job CPU time was **13.095233151 seconds**, wall time **15.761186774 seconds**, and maximum RSS **175,048 KiB**. The complete preparation function used **11.827472164 CPU seconds** and **11.828547388 wall seconds**.

## Code and invariant

The five exact edits are confined to `positioned_union_inverse`. The new Core is **70,475 bytes**, SHA256 `d85757b3872c955c1de39f912c98c1c945cdb8afee53199040344c1740a634d8`. All remaining Core bytes are unchanged from the 69,674-byte parent. The full old and new files, five intermediate states, and reversible edits are in [WHOLE_CORE_INVERSE.frozen.json](WHOLE_CORE_INVERSE.frozen.json).

A pin may be reused only when the next state is the identical immutable `bytes` object from the immediately preceding state. Every new state is hashed in full. Independently copied pin dictionaries preserve the identity and mutation behavior of the proof. Complete baseline and semantic-source equality checks remain in place.

## Actual complete validation

The 49,396-byte original proof is exactly reproduced, SHA256 `1486c24a74ba8bdec9bd67a79e5092b0f458d5d3e0cdcac37aff62a71746058d`. All 75 inverse transitions and all 75 forward transitions are retained. The root independently reconstructed and compared the entire ordered sequence of **444 pin calls**, including **154 complete state hashes** and **2,417,134,515 input bytes**.

All **20 controls** passed: one complete 75-step non-tail helper fixture, the original twelve malformed-input cases with identical outcomes, two mutable-input rejections, and five identity, aliasing, and stale-pin mutations. The complete fixture also checks that all 152 proof pin dictionaries are independent. Original inputs were reread after execution.

The [actual report](actual/REPORT.json), [complete profile](actual/COMPLETE_PROFILE.json), [all controls](actual/COMPLETE_CONTROLS.json), [whole proof](actual/COMPLETE_ORIGINAL_INVERSE_RESULT.json), frozen executable controls, complete raw process records, and full exact transport archive are included. The root verified every byte of all seven actual files. Frozen and actual inverse JSON objects agree; their differently ordered raw serializations retain separate hashes.

## Admission scope

This closes the standalone original-budget preparation check for this exact Core change. The current AI SOURCE stage retains its previously frozen Core identity. End-to-end SOURCE admission, the same-image full 3,043 native population, and production subsystem coverage remain separate pending gates. The original SOURCE limit remains **180 seconds / 2 GiB**, with all original semantic populations, 64 compiler units, 65 build children, fourteen limits, and the 16 MiB image ceiling preserved. The interrupted original profile does not provide a completed end-to-end timing baseline.
