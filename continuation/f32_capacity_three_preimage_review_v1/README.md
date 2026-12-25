# Three further F32 capacity capsules: exact source locations

This package locates the fixed BatchNorm branch, closed F32 CFG, and round/sign alias capsule endpoints in the published Pool source. It does not apply these edits or change a production entry point.

## Complete input scope

The reference is Pool input `c69aa8b9d53cd3925867ffa8ce5bb47ec3d063f3` and derivation `77f818f592b9b341306f8fab6142a89feebbd525`. Original capsule files are fixed to main commit `b5cb0adeef348ecc49dff14d4d7528124be7fdc0`, tree `cc14675448c2030624173cdf507e8760663fe88c`.

The review reads 31 whole files, 3,013,988 bytes. Six complete units contain 693 definitions: scan3920v1_11, scan3920v1_15, scan3920v1_16, scan3920v1_19, hardsigmoid_inplace_r46_v1 and silu_inplace_f32_forward_v1. The two split units are joined from their exact original parts, checked against the original export/recovery manifests and current Pool source82 descriptors. The complete 64-unit aggregate is not rebuilt.

## Exact current locations

| Capsule | Complete targets | Current state |
| --- | --- | --- |
| BatchNorm branch | batchnorm_eval | Exact before body |
| Closed F32 CFG | mish_inplace_execute32_r46_v1; native_f32_nan_to_num; native_f32_nan_to_num_word; native_f32_prelu | All four exact before bodies |
| Round/sign aliases | opt_in_rounding_f32_backward; opt_in_sign_f32_backward; rankn_rounding_f32_word | All three exact before bodies |

All eight complete before/after headers are identical. The two canonical alias targets also match their whole original bodies: opt_in_round_f32_backward in scan3920v1_15 and opt_in_round_f32_word in silu_inplace_f32_forward_v1. The three original duplicate bodies differ from those canonical bodies only in their declared names. The round/sign proof and exact unit and aggregate patch entries agree. This locates the bodies; it does not verify a newly assembled call or import graph.

All three original capsule limit maps equal the existing fourteen Pool limits. The original donor populations and native images remain separate from the current source. No independent image savings are summed.

## Next integration boundary

The eventual successor must bind its actual parent after the in-progress Dropout/IndexedAdd, Gather/Concat and pure/Shrink work. It must preserve the complete changed-function inverses, current callers, effects, imports, owners, typed interfaces, module dependencies, all source82 and client14 material and original limits. This report does not replace any of those checks. CPython, compiler/linker, native, numeric and capacity qualification require their own actual execution.

## Reproduction

Invoke `await Function(entryRaw)()(IO,H)` on replay.js. The entry reads complete fixed inputs, executes 198 source-location checks and requires the complete result to equal findings.json byte for byte. The source review and closed replay were performed by root using hosted JavaScript. No Python or native program, workflow, test population or toolchain was changed or executed.
