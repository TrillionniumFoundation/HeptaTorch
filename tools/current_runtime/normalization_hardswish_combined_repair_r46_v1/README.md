# Hardswish and normalization HIA repair source

This frozen complete program has 4,328 functions, 64 source units and 82 source files. It combines kind64/kind65 cast delegation through the complete original F32/F64 engines, LayerNorm history and Saved ownership fixes, Welford statistics, strict F32 Parameter leaf admission, the two Saved source dtype conditions, and ordinary F32 LayerNorm affine rounding. All 4,297 original owners, original typed ABIs and fourteen compiler limits are preserved.

## Restore and build

    python3 -I -B -S restore_source.py --output /absolute/source-package
    python3 -I -B -S /absolute/source-package/REBUILD_SOURCE.py --output /absolute/reconstructed --build-native

The five canonical base64 shards contain every byte of the full 80-file fourway source, all fourteen original clients, complete function/unit/client deltas, and the fixed compiler/linker. No unpublished host directory or remote source fetch is needed. Reconstruction writes the full candidate, client14, the complete fourway base inverse, both numeric/cast donor inverses, and the previous combined 82-source/14-client inverse. Use a host compatible with the bundled native toolchain.

REBUILD_SOURCE.py and RECONSTRUCT.py at this namespace root are exact review copies. Invoke them through the restored package as above. The hia/ tree exposes the fifteen complete original before/after functions and 31 final new functions. Parameter donor files preserve the exact independently qualified kind64 bodies, while PARAMETER_DERIVATION.json records the precise changes replayed over the actual kind65 functions. The original 64/65 selectors are preserved.

The client/ tree contains complete before/after _tensor.py. Thirteen other clients remain byte-identical, and every base/donor/previous client tree has a complete inverse.

## F32 affine behavior

When a real bias tensor exists, the final normalized value times weight plus bias uses the complete existing integer-based fmaf implementation. No F64 multiply/add approximation replaces FMA. With an absent bias handle, including the tracked core, the original mulf followed by addf is retained. After creating the original core and main graph nodes, the tracked F32 main is filled from the original x/weight/bias; this adds arithmetic work while preserving the actual core, parent graph and Saved ownership. The F64 affine-copy path and all backward functions remain unchanged.

## Actual validation

The full cold build completed 65 child processes. All 64 compiler inputs, all 65 products and the complete linker request were independently re-read and checked. The same native image was then run against all four original frozen populations below, with unchanged plans, references, workers, tolerances, error comparisons, Owner predicates and fresh replay.

| Frozen population | Passed / cases | Owner and fresh replay |
| --- | ---: | ---: |
| joint160 | 160 / 160 | 160 / 160 |
| mutation32 | 32 / 32 | 32 / 32 |
| hardsigmoid160 | 160 / 160 | 160 / 160 |
| hardsigmoid32 | 32 / 32 | 32 / 32 |

See QUALIFICATION_SUMMARY.json and the complete controls/ and qualification/ records for all actual results and failure IDs. Earlier failed combined and client-only stages remain in history/; those results are not overwritten.

The separate high-rank F64 failures remain open. Root-owned regression reports must explicitly bind this same native image before being associated with it. This package establishes only its recorded original populations and does not claim a complete PyTorch rewrite. The stopped geometry and VM investigation is not resumed.
