# Fixed PyTorch BF16: incoming layout decides the accumulation path

This is a read-only source analysis of PyTorch commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` and the complete fixed `special4.py` fixture. It starts no Torch or HIA process and changes no production source or numerical assertion. All 24 complete input files (1,323,458 bytes) are preserved here, with whole SHA-256 and Git-blob SHA-1 identities in [review.json](review.json). Upstream's original license is preserved in [official/LICENSE](official/LICENSE).

## Result for the reported identity case

The second accumulation uses the stored continuous leaf gradient **and the still-strided incoming seed**. The three TensorIterator operands have coalesced byte strides **(2, 2, 4)** for output, stored gradient, and incoming gradient. They therefore use the scalar C++ callback for all 64 BF16 elements. In this fixed implementation that callback canonicalizes NaNs to **0x7fc0**.

The earlier failure summary reversed the two sides. The unchanged fixture's diagnostic passes the wanted object first and actual object second. Native's corrected reading is **Torch wanted 0x7fc0; HIA produced 0xffff**. That order is independently established from fixture lines 307–313. This analysis has not independently reopened the complete raw reference/failure report; its supplied identity is recorded separately in review.json.

Native's maintainer reports that HIA first canonicalizes the incoming contribution and then selects the dense accumulation path. If that is the actual branch, the source analysis explains the difference: changing the incoming byte stride from 4 to 2 changes which BF16 conversion the fixed reference uses. This report does not claim to have inspected or executed that HIA branch.

## Why the seed remains strided

The fixed fixture creates a detached leaf of shape (2,2,2,2,2,2), strides (2,3,4,8,16,32), offset 1, and 70 storage elements. The identity route takes two ordinary preserve-format clones and retains both clone gradients. Each supplied backward seed has logical strides (64,32,16,8,4,2), so adjacent logical BF16 values are four bytes apart. The fixture sets one intra-op thread and uses ordinary first-order backward. After the second call it clears all stored gradients.

The fixed source chain preserves that incoming layout:

1. Python's gradient argument preparation appends the supplied same-shape gradient.
2. The derivative declaration for clone returns the incoming gradient.
3. Each retain-grad hook stores its own contiguous clone on the first call or computes its stored gradient plus the incoming gradient on later calls. It returns an undefined TensorBase.
4. The single-tensor prehook requires that undefined return and returns the original input list. Retaining a gradient does not replace the gradient passed upstream.
5. A single CPU contribution enters an empty InputBuffer by move. Equal shapes require no reduction, and equal BF16 dtypes require no cast.
6. AccumulateGrad moves that received tensor into new_grad. On the second ordinary dense accumulation it adds new_grad into the existing gradient directly.

The first stored gradient is row-major because this leaf is not non-overlapping and dense. That storage contract concerns the saved gradient; it does not require later incoming gradients to adopt the same strides.

The retained clone gradients use an out-of-place add rather than the leaf's in-place add, but the callback still receives a dense stored operand and the unchanged strided incoming operand. This distinction is recorded separately; the report does not conflate their version or alias semantics.

## The actual add implementation

Add is generated in this fixed revision. It is not defined as add_kernel inside the inspected BinaryOpsKernel.cpp.

- native_functions.yaml delegates add_.Tensor to structured add.out and includes BF16 in the Generic add implementation.
- torchgen/dest/ufunc.py emits scalar and vector callbacks to cpu_kernel_vec.
- ufunc/add.h makes the scalar callback evaluate self + alpha * other. Its vector callback calls vec::fmadd(other, alpha, self).
- BF16 scalar operators use the scalar float constructor. Its NaN branch emits 0x7fc0.
- The AVX2 BF16 fmadd specialization computes two FP32 vectors and calls cvtfp32_bf16. That converter's unordered lanes become 0xffff.

The scalar path is a C++ callback distinction. basic_loop can itself be auto-vectorized by a compiler; this report does not equate that source path with an absence of SIMD instructions.

## TensorIterator derivation

All six dimensions have size 2. The output and stored-gradient byte strides are (64,32,16,8,4,2); the incoming seed's are (128,64,32,16,8,4). Their preferred iteration order is the same.

Reversing dimension order gives increasing strides, then every adjacent pair satisfies the coalescing equality for all three operands. The result is one dimension of length 64 with byte strides (2,2,4). The offset has already been applied to the seed's data pointer and does not alter this stride test. Because every operand has BF16 dtype, the common-dtype machinery does not create a FP32 input temporary.

The explicit vector branch requires the output and every input to have element-size byte stride. A special alternative allows one input to have zero stride while every other operand stays contiguous. Neither condition accepts (2,2,4). The selected branch is therefore basic_loop over the full 64-element range.

## Vector prefix and scalar suffix when inputs really are contiguous

The AVX2 BF16 vector has 16 lanes, but this loop is unrolled by **two vectors**. For each eligible inner-loop invocation of length n:

- explicit vector elements = 32 × floor(n / 32);
- scalar-callback elements = n mod 32.

For example, a contiguous 16-, 17-, or 31-element segment is entirely scalar in this implementation. A contiguous segment of 32 has 32 vector elements; 33 has 32 vector elements plus one scalar element; 64 has 64 vector elements. The complete integer-only derivation table is in review.json.

This rule applies to each TensorIterator inner segment or task range. Global tensor length, rank, an already-contiguous output, or the leaf's original stride pattern alone is insufficient. Different layouts may produce multiple inner segments, or the single-scalar-input branch.

## Implementation boundary

Keep the stored-gradient layout and the incoming-gradient layout distinct when matching this fixed reference. Do not change a global BF16 conversion constant: both scalar 0x7fc0 and explicit AVX2 0xffff are intentional behavior in the pinned source. A transformation that materializes a contiguous contribution before accumulation can change bitwise NaN results even if all logical finite values and the final output layout remain unchanged.

The identity-route analysis does not establish the layout of an as_strided/direct_view backward contribution, nor does it establish behavior for another ISA, compiler build, higher-order backward, sparse/vmap paths, or a generic graph with multiple incoming contributions. Those routes need their own source or actual evidence.

## Evidence

review.json provides full file identities, exact source-line references, the arithmetic derivation, the source/inference boundary, and the corrected diagnostic order. The complete original source files are under official/ and case/. The independent conversion-only review is in main commit 885e1c7848cdbb68d5507dd815abd16e35d156c5 at reports/bf16_avx2_nan_conversion_d0f2_v1/.

No new numerical PASS, native execution, or full35 qualification is asserted here.
