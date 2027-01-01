# RMSprop F32 denominator repair

This candidate changes one call in `rmsprop_math_denominator`: the original `sqrtf` call is replaced by the existing `adam_f32_sqrt_exha_r46_v1`. The original square-root function and the existing Adam provider remain byte-for-byte unchanged. The HIA signature, all surrounding operations, physical unit imports and exports, the other 4,542 runtime functions, and the original fourteen limits are preserved.

## Actual discrepancy and fixed reference

The first public RMSprop run completed its queue with eleven complete passes, eight failures during normal high-rank reference release, and one numerical failure in case 19. That complete failed run is preserved by the parent delivery ledger `5141fa2bf0cebb0ee043599c5530ee6ee5c38beb`.

Case 19 uses ordinary F32 tensors of shape [2,17], parameter strides [17,1], and gradient strides [0,1]. At the zero-gradient update, momentum elements 6 and 28 differed by a few ULP. A separately identified fixed-Torch intermediate observation reproduces the captured reference state exactly. Its centered variances agree with the original HIA, while the square-root results differ. Changing the centered fused expression to separate multiply/subtract did not resolve the discrepancy; that original diagnostic is retained.

The fixed upstream source identifies the CPU square-root route through UnaryOpsKernel and vml.h to the MKL high-accuracy implementation. This supports using the already existing reference-compatible HIA provider locally. It does not establish a universal binary or system-library equivalence claim.

## Completed independent processes

| Identity | Work | Observed total child CPU | Outcome |
| --- | --- | ---: | --- |
| 86788 | Original HIA component, all 34 values and full call/return capture | 1.103204 s | PASS; reproduces the original native values |
| 2426 | New fixed-Torch intermediate observation, complete 15,400-file site admission and final reread | 26.048583 s | PASS; reproduces the captured reference state |
| 89398 | Candidate HIA component, 34 elements × six intermediate/final values | 1.494053 s | PASS; all 204 bit patterns equal the fixed reference |
| 18103 | Atomic complete-113 preparation | 11.320417 s | FAIL; original 10 CPU / 15 wall limits exceeded |
| 38719 | New independent complete-113 reader and original full-64 source checker | 3.489706 s | PASS; source correctness only |

The candidate component uses the unchanged 7,092-byte original VM, a complete 35-function HIA closure, 134,334 actual VM steps, and the original 20,000,000-step limit. The six compared values are the effective gradient, updated square average, updated gradient average, denominator, momentum buffer, and parameter. Complete inputs, function bodies, block observations, and call returns are preserved.

The reference and source components retain their original 90 CPU / 120 child wall / 150 outer budgets. The HIA components use 256 MiB; the fixed reference uses 2 GiB. The complete-source preparation and independent reader each retain 10 CPU / 15 child wall / 20 outer / 256 MiB. Every process has a separate original request, streams, terminal, and physical identity.

The failed preparation wrote a complete package before the original source checker timed out. Its report, traceback, and terminal remain FAIL. The later reader does not overwrite that history or grant atomic preparation success.

## Source and exact relation

Candidate runtime: 15,889,856 bytes, SHA256 `de372dbbb3ab0b1cb195887f28742aab4cc7d2abb6d928b070be6505c4090edd`.

The complete runtime counts remain 4,543 functions, 44,543 blocks, 210,586 instructions, and 64 units. Of the 113 package files, 109 are unchanged. The complete runtime, unit, manifest, PROFILE, and ENTRY relations are reversible, and the independent reader reopens all parent and candidate inputs at completion.

The affected physical unit is `source82/tools/current_runtime/source/units/integration3941_partition_r40_v1.hepta`. Both the denominator and the existing provider are already defined in that unit. No import, export, or public ABI is added.

## Complete custody

The 45 JSON transport parts reconstruct the entire 8,669,936-byte ZIP, SHA256 `5721b0abcf05ae6d8f95510ed8e426d08a245d6772c64a38b4f7e61af7ee5298`. The archive contains 222 original files plus its complete census. All 44,818,118 original decoded bytes were read, hashed, CRC-checked, and reread with their physical versions before the capture completed. Capture process 19377 passed with 3.403858 seconds of total child CPU under its original 60 / 90 / 120-second and 512 MiB limits.

The outer INDEX identifies every part and the complete archive. Restore parts in offset order, strictly decode their base64, verify each binary pin, then verify the whole ZIP and every member against CENSUS.json before using the package. Original execution paths and versions in the reports describe the historical inputs; restored copies have new physical identities.

The separate Half header review is static only and is included for the parallel Adam work. It grants no native, model, or whole-domain qualification.

## Remaining execution gate

This delivery has no new native build or public RMSprop20 execution. The normal-release repair is owned by the source task and is to be combined through exact function relations under a new source identity. The final combined image must complete its own original native, machine, and public application gates. Neither the original failed native20 nor the failed atomic preparation is reclassified by this delivery.
