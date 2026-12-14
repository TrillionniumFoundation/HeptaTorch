# Explicit seeded VJP for a strict Half/BF16 view — inactive wire 166

This increment implements one backward operation over an already validated rank-N view. It returns the vector–Jacobian product for the supplied seed as a new noAD Tensor. It does not enable the old autograd engine for new dtypes and does not update `.grad`.

## Frozen source and actual status

Parent: 1542 functions, 5,062,247 bytes, SHA256 `329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1`, actual Git `1db891a39d3af72982a1ee9b195e45561b480ee1`.

Candidate: 1554 functions, 5,094,534 bytes, SHA256 `996d8cc4625e629044a387f7417a15213e5954e91260e739f8629b1f6c7aaa8d`, actual Git `8e6b33a5657c0aa67ff1119ee9655587c0308969`.

There are 12 appended functions. Only the public `command` body changes. All 1541 other parent bodies and their order are byte-identical. The exact old command is retained under `rankn_typed_view_vjp_previous_command`. The whole derivation includes the complete forward construction, reverse construction and every new body.

The operation data path has 72 functions; the separate complete delegation closure has 1301 functions. The smaller closure must not be described as the whole command-dispatch closure.

Local validation includes the original complete source parser and partitioner (1554 functions, 18,998 blocks, 71,562 instructions, 30 complete partition units), a full typed SSA check of all 13 changed or added bodies, and a whole-HIA Owner model. These are local results, not a remote SOURCE, compiler, native, wheel-reference or OOM result. Individual finite model outcomes are recorded separately.

No new Torch reference has run. The new observer is fail-closed and has no approved execution request. Its 24 recipes are a new backward reference proposal, not reused forward qualification.

## Actual missing capability addressed

The parent still routes its old backward engine through `dtype_backward_admit`, which rejects a nonzero dtype. Its old gradient allocation, shape and accumulation path uses the old rank-at-most-four/F32 representation. The new 1542 differentiable-view functions provide forward identity, geometry and graph ownership, but do not make this numerical backward path accept Half or BF16.

Wire 166 is a separate explicit seeded operation. It does not relax `dtype_backward_admit`, `native_targeted_grad_admit`, old gradient accumulation, old overlap helpers, or any existing opcode.

## Request and result

The command is eight u64 words:

| Word | Meaning |
|---|---|
| 0 | 166 |
| 1 | Wire version 1 |
| 2 | Action 1 |
| 3 | Existing differentiable-view handle |
| 4 | Its direct strict-leaf base handle |
| 5 | Independent noAD seed handle |
| 6–7 | Zero |

The response uses the existing four-word header and returns a new noAD Tensor handle, with no inline data. Existing rank-N noAD query, detach-alias, mutation and release operations apply to this result. Original wire 165 continues to manage the AD base and view.

Version/action/reserved-field errors are status 7. Invalid or stale handles retain the original lookup error. A valid live input outside the finite implementation domain is status 2. Allocation errors retain the existing error code. Successful results have fresh Tensor/Storage/Version identities; the input graph and input values are unchanged.

The operation is defined for the single direct view edge in its request. It does not walk other outgoing edges, combine multiple view contributions, consume the retained graph, or accumulate into a leaf gradient.

## Supported first domain

Both data tensors and the seed have the same dtype: public Half (5) or BF16 (6). Base and view ranks are 5 through 64. Seed rank and every shape component equal the view's. Base and view are nonempty. The base has at most 262144 elements; the view has no more elements than the base. Each admitted base/seed Storage is positive, even-sized and at most 524288 bytes.

The base must be C-contiguous, ignoring strides on size-one axes. It can have a nonzero storage offset and unused prefix or suffix capacity. The view is the validated direct op44 view of this exact strict leaf. Its complete addressed span must lie inside the visible contiguous base, not merely somewhere inside the backing Storage.

View strides are admitted only when the rank-N sufficient non-overlap condition succeeds. Size-one axes are ignored. Every nontrivial stride is positive, distinct from the other nontrivial strides, and greater than the total extent contributed by all smaller nontrivial strides. This accepts permutations, slices and holes, but deliberately rejects some layouts that a more general overlap solver might accept. It never uses the parent's old rank-at-most-four overlap helper.

The seed may have a different physical layout, storage offset, gaps or repeated read addresses, provided the original descriptor and rank-N checked-offset routines validate every read. It must share neither Storage nor Version with the base. Because the view shares the base's Storage/Version through the original validated view relation, this also excludes a seed alias of the view.

Empty views, overlap accumulation, noncontiguous bases, seed aliasing, shape/dtype mismatch and other unsupported shapes remain explicit implementation restrictions. They are not automatically upstream errors.

## Address map and complete output initialization

Storage offsets in the HIA descriptor are bytes; strides and shape coordinates are elements. Half/BF16 width is two bytes. Admission checks both offsets are even before computing

`delta = (view.storage_offset_bytes - base.storage_offset_bytes) / 2`.

For each view logical coordinate, the destination is

`delta + sum(coordinate[axis] * view.stride[axis])`.

This is the base's C-logical index because the base is contiguous. Checked extent arithmetic proves every destination is below the base element count. The view's non-overlap proof makes the mapping injective, so no accumulation is necessary.

The output is newly allocated with the complete base shape, canonical C strides, zero byte offset and new Storage/Version. Every output data byte is first zeroed. Selected positions then receive the seed's two raw bytes at the corresponding seed logical coordinate. Unselected positions therefore contain positive zero. Selected signed zeros, finite values, infinities and NaN payloads are copied without conversion or arithmetic.

Output geometry is independent of the base's singleton strides. The scalar version starts at the allocator's zero value; the kernel does not bump an input version or the new result version.

## Mathematical operation and separate metadata reference

The frozen upstream derivative is `as_strided_backward` from PyTorch commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. In its non-overlap branch it creates zero storage and copies the incoming gradient through the output geometry; overlap instead uses accumulation. Its returned gradient can itself be a view of intermediate Storage.

The new reference therefore records both complete results:

1. `torch.autograd.grad(view, base, seed, retain_graph=True, create_graph=False, allow_unused=False)[0]`
2. `raw_grad.detach().clone(memory_format=torch.contiguous_format)`

The mathematical VJP and the metadata/export convention are distinct. The HIA result implements the second, explicitly normalized export. The observer records all 17 fields of both objects; no raw-gradient stride, offset, alias, initial Version or export metadata has been claimed from an unexecuted reference.

All six frozen upstream files are included with exact pins. The derivation formula, overlap and copy branches are tied to those full sources. Half/BF16 overlap accumulation dtype/rounding is outside this first domain and is not inferred from the copy path.

## Ownership and failure behavior

All original state/descriptor/view validation, Tensor/Storage/Version public interfaces and the external Owner implementation remain intact. The fresh output's geometry ownership follows the original `rankn_make_descriptor` path. Input Tensor, descriptor, Storage, Version and full geometry/data witnesses must remain unchanged.

The public `step` transaction performs failure rollback. The new low-level allocation routines do not independently reclaim partial allocations on a direct-entry failure. The local model uses the original complete Owner module and actual HIA functions; a genuine second malformed command has already tested rollback after a full successful scatter. This is not a claim of measured native OOM recovery.

The finite model also checks existing audits, alternating base/view/result release orders, and retirement of all modeled public Tensor/Storage/Version identities. A source interpreter result is not interchangeable with compiler or native execution.

## New fixed reference proposal

There are 24 frozen recipes, 12 for each dtype. Six per dtype exercise the supported first domain: rank-five identity with offsets, permutation, slices with unselected zero gaps, rank-six view with repeated seed reads, rank-64 permutation and rank-64 singleton base. Six per dtype characterize explicit restrictions: zero-stride view, equal-stride overlap, noncontiguous base, empty view, true seed alias, and seed shape mismatch.

The observer executes the Torch operation for every recipe regardless of the implementation-domain label. It distinguishes constructor, backward and export errors. Before/after input images, raw and exported gradient images, alias relations, `.grad` state, weak liveness and interleaved release observations are preserved. The original complete 17-field snapshot body is copied unchanged from the frozen prior observer.

The integer coordinate enumerator is an independent address and byte-copy model for the supported domain. It is not a floating-point autograd oracle and does not manufacture expected results for unsupported reference rows.

## Remaining gates

Before any new remote reference, the source closure, fixed official wheel, Python, lock, whole installed/base custody and exact resource request must be bound and independently reviewed. Before any native claim, this candidate requires its own full SOURCE, 30-unit cold build, exact input/ELF/Owner bindings and complete numerical/metadata/lifecycle capture. None is inherited from the 1542 forward work.

The old generator SSA failure, the later local harness lexical failure, the local reset/lost report boundary, and every new execution identity remain recorded. The recovered model and parser reports are new actual local outputs, even where deterministic content equals an earlier lost report.
