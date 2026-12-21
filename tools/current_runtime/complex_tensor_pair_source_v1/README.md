# Complex Tensor pair arithmetic: checked bounded successor

This source package reconstructs the exact 39915600f15a22da53554ac003fcef0dd2200e5fa976172ea0dc0d9f4817beaf runtime and final 3927596621bfeec525544d6935436381e23a2e3df59b04af856cd8bc302e6436 manifest. The actual separately built executable is 13,971,456 bytes / 0468134f6a0866760e8a155e1c727b567e9807fc1d0f89a4c00c3acf53f088a0. The package contains complete changed source, exact unit reconstruction recipes, input/output pins, and a lossless capsule of frozen fixtures, runners, reference summaries, original failures and completed observations. Full machine images and per-session raw-frame custody remain in the original task roots and are a separate additive publication; this package does not claim to contain them.

## Implemented domain

Native command 2 kinds 257..260 implement add, sub, mul and true division for Tensor operands with at least one complex operand. Permitted dtypes are F32, F64, C64 and C128; operands must have no autograd tracking and ranks 0..4. Right-aligned broadcasting follows the existing shape contract. A nonempty result has at most 256 elements. Zero-element results retain the existing empty geometry rules. Existing real strided/offset/overlapping inputs and previously produced noncontiguous complex layouts are read through their logical element addresses. New outputs use the bounded broadcast result layout. This does not introduce complex autograd or general complex view operations.

Precision promotion respects dimensional precedence: if just one operand is rank zero, the dimensional operand selects single versus double component precision; otherwise either double-precision operand selects C128. Actual frozen reference observations, including C128 scalar + dimensional F32 -> C64, are retained in the evidence capsule.

Tensor._binary adds the protocol bias only if either Tensor has a complex dtype. Pure real Tensor pairs retain kinds 1..4. Python-scalar routing is unchanged by this package. The exact two-method zeros/ones(dtype=None) fix already present in the f077 baseline is preserved.

## Floating-point and refusal details

Addition/subtraction retain the complex alpha multiplication order. Finite complex division uses the ratio branches from the pinned PyTorch complex implementation, with the three required fused multiply-add steps and the existing native software arithmetic. The reuse of native_elu_fma64 is limited to finite lanes and a ratio with magnitude at most one. That helper is not asserted to be a general IEEE FMA. Nonfinite or zero-denominator inputs keep the existing lane path. The upstream source and license are included.

The new command-domain rank check runs before the legacy public argument resolver can issue status 7. Only opcode 2 with kind 257..260 is selected. Both handles pass the complete original rankn_previous_public_node path, including resolve_handle's same-frame reference resolution, before a rank greater than 4 is refused with status 5. The old complex command guard from its original start block onward is unchanged. No sticky error is cleared.

The numerical policy is frozen: classification, infinity sign and signed zero are checked, finite comparisons use the original four-ULP bound, and NaN words are retained without claiming all NaN payloads equal. No fixture or tolerance was adjusted to fit a new output.

## Preserved history and observed limits

The initial df29 candidate had 629/640 numerical passes and 40/48 refusal passes: eleven division cases and eight rank5 refusals failed. The FMA successor 1d59 had 640/640 numerical passes but retained the same eight refusal failures. Both populations, full failed-case summaries and their reports remain frozen. Eight rank5 cases exercise a complex left operand and a rank5 real right operand; they do not independently establish the reversed case.

The final executable's completed frozen results are recorded in evidence/results.json and the lossless capsule. The two additional same-frame controls exercise a newly created complex scalar on either side of a binary operation, then release the temporary scalar in the same frame. Old-ABI eight-case evidence is on the ff86 predecessor; it is not execution evidence for the default 3844 image.

The original 31-unit builder, compiler, linker, inspector and fourteen resource limits are unchanged. The final runtime has 3,774 functions: 3,768 old bodies are unchanged, two old bodies change, and four helper functions are added relative to the 902d baseline. The final layout preserves the independently checked whole-function repartition and has 31,728 external call sites, below the original 32,768 limit.

This remains a bounded numerical implementation. source33, original35, default promotion, general complex autograd and full PyTorch rewrite qualification are all false.

## Reproduce source and inspect observations

Use Python 3.12 or newer, an exact 902d construction candidate, and the pinned original compiler/linker directory:

```
python -I -S -B verify.py
python -I -S -B restore_evidence.py --output /absolute/new-observations
python -I -S -B verify.py --basis /absolute/902d/candidate --toolchain /absolute/toolchain --output /absolute/new-source-review
```

The last command runs the public materializer, compares all 33 source/manifest products to the actual final inputs, checks the complete source and unit inverses, and runs the original builder in check-only mode. It does not compile or execute a native image. Every source operation uses fresh output directories and checks the original inputs' bytes and physical identity before and after. The exact complete before/after Python files and source bodies are independently available without decoding the observation capsule.
