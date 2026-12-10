# Native F32 SELU source candidate

This module adds an out-of-place, first-order-autograd SELU implementation to the exact 1063-function parent source. The public request is command `3`, selector `65555`; its saved graph operation is `76`.

The source candidate has 1069 complete HIA functions: six additions, six changed integration bodies, and 1057 parent functions retained byte for byte. It has passed the complete original800 source inverse and 40 local corruption controls through both production source readers. Native numerical qualification is pending the shared GLU/SELU/refresh successor build. No earlier ELF qualification is transferred.

## Numerical implementation

The pinned upstream SELU definition calls ELU with alpha `1.6732632423543772` and scale `1.0507009873554805`. The CPU kernel converts the constants separately to F32 and multiplies them in F32 before using the negative coefficient.

| Constant | F32 word |
|---|---:|
| alpha | 1071000957 |
| scale | 1065778527 |
| alpha × scale, rounded in F32 | 1071712614 |

Both the coefficient calculation and every output/gradient calculation execute in HIA. The implementation uses the existing, unchanged native ELU scalar/vector exp and expm1 primitives and the native F32 multiplier.

Forward uses `expm1(x) * coefficient` for strictly negative inputs and `x * scale` otherwise. Backward retains upstream multiplication order: `((dy * 1) * coefficient) * exp(x)` on the nonpositive branch, and `dy * scale` on the positive branch. It does not reassociate these multiplications.

The strict reference probe found 8800 finite word differences between actual SELU and an alpha-only ELU followed by a separate scale multiplication. This is why the coefficient is formed before the negative result is multiplied.

The upstream scalar and vector NaN branches differ. A scalar NaN input produces `dy * scale` in backward; the vector branch produces NaN. The existing ELU TensorIterator phase helper selects the corresponding HIA path, including the scalar remainder of a length-17 tensor. Signed zero is preserved in forward; either zero has derivative equal to the negative coefficient. Infinite seeds retain the original multiplication behavior, including invalid infinity-times-zero results.

## Tensor and graph behavior

The forward entry refreshes an existing view before reading tensor metadata or allocating the output. It uses the original integer pointwise layout routine. Backward reads the saved input and the incoming-gradient layout, computes one owned contribution per input element, and accumulates through the existing `gadd` mechanism.

The five membership insertions cover saved input, direct gradient routing, owned incoming contributions, the ELU layout branch, and preserved gradient targets. The previous unary and backward dispatch functions are retained as complete aliases. The projector can restore the full 1063 parent, then the original800 source, byte for byte.

## Frozen qualification proposal

The producer and independent pure reader are already frozen in the source contract. The proposed native gate contains 2680 rows, including 1440 original view/seed geometries, 1008 constant special-value and tail rows, 224 mixed-lane rows, and eight overlap-cancellation rows. It includes 1344 first backwards and 1232 direct-leaf rows. New finite probes straddle the positive overflow threshold around F32 word `0x7f73a597`.

The 26 lifecycle cases retain repeated backward, saved-input mutation rejection and same-view recovery, output mutation, public root/view release, retained-gradient object lifetime, complete Owner rollback after late packet failure, and bounded dtype rejection. The real forward-allocation refusal and recovery gate retains its address-space pressure and complete physical replay.

Finite tolerances are frozen at relative `2e-6` and absolute `2e-7`. NaN class, infinity sign, zero classification and sign, tensor metadata, storage/owner relationships, and rollback bytes remain exact predicates. NaN payload identity is not claimed.

The source contract describes the tested proposal; it does not declare native PASS. There is no in-place SELU entry or new support for other dtypes, higher-order differentiation, other devices, or the complete PyTorch API.

## Reproducible identities

- Parent source: `272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14`.
- SELU source: `a1322e070e228405cce6cacc4fa09e282c8d44a6aedb0514a32d5aae9581641b`.
- Project: `28473d44475d74815dbe69427e33474dfeeb02bad4692c64d6a56dcc6f65832f`.
- Source contract: `ccc440db542394c5bb24adca414da9cc294217af86cfed7e02e846ddc4f6390c`.

`project.py`, `seal.py` and `source_controls.py` implement complete source restoration. `build_pair.py` is a full-byte derivation of the frozen parent build driver with three identity-label changes; `build-driver-derivation.json` records its inverse.

The reference-only premeasurement used the original eleven provenance checks and all 12,567 installed-wheel-member checks before and after execution. The complete report records 5850 constant/tail observations, 80 mixed-lane observations, eight geometries, 24 mutation observations and 16 same-view event-order observations.

The first launch has a retained historical-unknown retirement fence. Two subsequent probe errors (syntax and an absent observer attribute) are retained separately; neither executed native code. The final strict reference probe exited successfully. See `RESULTS.md` and the evidence manifests for exact execution and publication boundaries.
