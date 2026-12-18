# Private F64 partial58 gradient accumulation

This producer composes eleven private native helpers and four complete private
function replacements onto the exact joint3323 source (10,883,846 bytes,
SHA-256 `8b484a36d4e21f2b016b910b26282ae1dad67efea415106ccdf354f78de5c73c`).
Its source gate restores every original parent byte, checks all emitted SSA
bodies and call arities, and preserves all 3,319 other original functions.

## Why this change is needed

The frozen partial3283 and joint3323 implementations passed the numerical and
Owner observations for the twelve shared-edge cases but failed strict fixed
PyTorch comparison at six gradient Version fields. In the rank-5 and rank-64
two-unary shared-leaf cases, the first gradient buffer is an exclusive unary
result. CPU InputBuffer accumulates into that buffer in place. The previous
native implementation performed the same addition without updating its actual
VersionCounter. Those original failures remain published and are not relabeled.

The native work area now includes one ownership word for each pending gradient.
The first contribution records whether its storage is exclusive. An in-place
merge increments the real VersionCounter; a merge whose first buffer aliases
storage allocates a fresh sum and starts a new VersionCounter. The decision uses
the cached buffer, not the operator of the next contribution. Matmul gradient
reshape, transpose, leading-rank reduction and same-rank reduction routes are
distinguished. The leaf gradient layout contract is applied after fan-in, when
the final buffer reaches AccumulateGrad. Unary gradient allocation follows the
original TensorIterator input order.

## Exact native changes

New helpers use the prefix `ranknf64partialversion_`: `raw_layout`,
`raw_contribution`, `unary_step`, `words`, `sum`, `matmul_owned`, `copy_leaf`,
`leaf`, `deposit`, `allocate_admit`, and `allocate`.

The original 3332 candidate exposed a real native regression: its sum and unary
allocation passed a private gradient to the original graph-only suffix
allocator. The unchanged original suites observed status 7 on all twelve
shared cases, four unary late-version cases, and fourteen retained unary cases.
Those failed observations are preserved. This successor uses a private clone
of the allocator. It admits a fully validated unbound F64 plain gradient with
no incoming graph edges and at most one work hold; other inputs follow the
entire original suffix admission. The public allocator remains unchanged.

The only replaced functions are `ranknf64partial_execute`,
`ranknf64partial_unary`, `ranknf64partial_matmul`, and `ranknf64partial_apply`.
The new private work allocation is `24 + 40 * (root + 1)` bytes. No descriptor
field is repurposed. Ordinary opcode 57, public dispatch, the opcode 58
dispatcher, original ready-heap order, Saved checks, Owner primitives, native
mathematical kernels and reference observers retain their complete parent
bodies. Active nonleaf retain_grad remains rejected by the original guard.

## Reproduction and evidence

Run `compose.py` with isolated Python (`-I -S -B`), `--parent` pointing to the
exact source above, and a fresh `--output` directory. The source inventory is
complete and hash checked. Outputs include the full aggregate, complete delta,
whole-parent inverse and source admission. The paired builder has a complete
recorded inverse back to the original partial3283 builder and uses the original
eight pinned portable build dependencies and native compiler/linker pins.

Source admission alone is not native or numerical qualification. Independent
double-cold compilation and unchanged original 20 shared/late-version cases,
eight held-root cases and sixteen retained-root cases must be executed against
the new image and joined to their original fixed-Torch references. The shared
scope is qualified only after all fourteen gradient fields, including Version,
match without tolerances. Existing evidence remains tied to its original image.
Passing these frozen suites does not qualify every dense/noncontiguous,
broadcast or arbitrary-fan-in graph admitted by the implementation, and does not
complete the full PyTorch rewrite.
