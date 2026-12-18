# Actual empty-view BF16 backward boundary observations

Original job 1a2867ec522-774e-39ad succeeded with exit code 0, no timeout and complete durable 315-byte stdout / zero-byte stderr at EOF. This fresh reference-only population contains 228 cases on the same whole fixed PyTorch wheel used by ../bf16_avx2_actual_boundaries_c10d_v1/. It does not execute a HIA binary.

The complete 1,376,346-byte report SHA-256 is 021f97ed26243a0af2bf11f58c80c6934ea265df2bdcfe7f19f61ff0c22cdf4f. Every source byte and all raw report ranges were independently read to EOF, with immutable versions and range SHA-256 checks. Every resulting logical word was then checked against the recorded arithmetic boundary rule. Eleven exact inverse edits recover the preceding complete strided diagnostic source.

Each case creates a detached strided leaf at offset 1, takes a preserve-format clone and performs a first backward with precisely specified BF16 seed bits. It then takes an empty as_strided view of the same leaf, clones it and backpropagates an empty seed. A read-only leaf hook returns None and records the complete actual incoming gradient shape, stride, offset, storage size and logical words without retaining any Tensor object.

The 19 leaf layouts comprise lengths 31, 32, 33, 63, 64 and 65 at strides 1, 2 and 3, plus the six-axis shape (2,2,2,2,2,2) with strides (2,3,4,8,16,32). Each is tested with empty shapes (0,) and (2,0,3), and six seed patterns including both signaling NaN signs, quiet NaNs, the quiet payload 0x7fc1, and a mixed finite/infinite/signed-zero pattern.

All 228 second incoming gradients were contiguous zeros with the full original leaf shape. All resulting gradient words matched addition of those row-major zeros to the saved row-major gradient: 32-element vector NaN prefixes (0xffff), followed by scalar tails (0x7fc0). Thus original holes in a leaf cannot be used as the layout of this empty-view contribution.

The actual initial gradient version depended on the route: row-major stride-1 leaves had versions 1 then 2; stride-2, stride-3 and the six-axis holey leaf had versions 0 then 1. The report preserves these actual values. No version normalization or assumption of a universal initial value was applied.

## Raw label correction

The executed source and raw JSON label the six-axis case original_rank6_overlap. This label was a naming error: its 64 logical addresses are distinct, span relative addresses 0 through 65, and have physical holes. The geometry is injective, not overlapping. The original executed source and raw report are retained unchanged; observed-boundaries.json gives the complete address enumeration and the accurate interpretation.

## Qualification boundary

This establishes the fixed reference behavior for these 228 cases. It grants no native-HIA, original-special4, original876, complete-original35 or full-PyTorch qualification. Non-overlapping dense transposed leaves are a distinct population and are not included here. The corresponding native regression must preserve actual gradient values, versions, input/Owner memory and cleanup behavior.
