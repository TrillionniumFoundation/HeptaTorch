# F32 Linear: the final graph and first-gradient layout

This increment implements `nn.Linear(..., session=...)` and
`nn.functional.linear` for the existing ordinary CPU/F32 native domain. It uses
the native generator and uniform-initialization command. No tensor arithmetic,
forward result, or gradient is calculated in Python. Default parameter values
are not replaced by zeros. The parameter objects, storage, and existing gradients
survive `reset_parameters()` in the tested domain.

The fixed PyTorch reference is the one capture from commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The original 42-case matrix, its
two separate F64 diagnostics, and its exact raw-bit/metadata comparator remain
unchanged. The final F32 result is 42/42 with 6,202 comparison nodes. F64 remains
unsupported and its two real failures remain visible.

## Four native function changes

1. `to_original_incoming_describe` calls the original delegate exactly once for
   a matrix-product node, checks its successful result and clean status, and
   gives the selected rank-two incoming gradient its actual matrix-product
   layout. The column-major predicate and resulting `[1, max(rows, 1)]` strides
   follow the fixed `FunctionsManual.cpp` matrix-gradient branches. It does not
   change errors or nonselected operations.
2. `native_incoming_mark_merge_preserve_targets` reserves the existing preserve
   storage for that same selected noncontiguous layout before backward begins.
   Both dimensions must exceed one before additional storage is needed. Existing
   validity, graph epoch, target, and repeated-contribution checks remain.
3. `to_original_gradient_direct` preserves the raw first product contribution
   for a right-hand matrix when the left input has rank one or is a one-row
   matrix. Each target element then has exactly one product contribution; this
   avoids adding a negative zero to an artificial positive-zero accumulator.
   Existing multiple-contribution paths are unchanged.
4. `linear` implements the actual contiguous vector-with-bias graph: view the
   input as `[1, K]`, multiply by the transposed weight, broadcast-add the bias,
   then view the output as `[O]`. The fixed `Linear.cpp` flattens this domain
   before `addmm`. Consequently the bias receives a real reduction contribution,
   rather than aliasing the user's seed through a same-shape add. Every
   nonselected old block remains, and each newly failing prefix returns through
   the existing error path without clearing its status.

The original `gradient_accumulate` and `history_accumulate_source` bodies are
byte-for-byte unchanged. An earlier proposal to suppress all first-copy version
increments was withdrawn. Its actual 41/42 result and all intermediate native
failures are preserved. No observer changes tensor versions or normalizes zero.

## Why empty gradients still follow the real layout contract

The fixed `grad_layout_contract.h` ignores only size-one dimensions. A size-zero
dimension still participates in stride comparison. The first-accumulation
fallback in `accumulate_grad.h` performs a real `copy_`, even for an empty tensor,
when the incoming layout does not satisfy the parameter's contract. Thus an
empty `[2, 0]` weight can correctly receive version 1 while `[0, 3]` can receive
version 0. The implementation derives these outcomes from actual matrix layout;
it does not branch on fixture names, empty numel, or expected versions.

## Validation and scope

The final program has 3,804 complete projected functions, 31 compilation units,
and 32,247 external calls. All original 14 resource limits and the original
compiler, linker, builder, and stack inspector remain. Four entire function
replacements invert to the complete fixed component/DAG basis; all 3,800 other
bodies are equal. The native build ran 32 real tool processes. An independent
reader re-read all 66 products and reconstructed the complete linker request.

On the final image, the unchanged module-assignment population (41 API and 6
Tensor cases) and parameter-container population (136 API and 8 Tensor cases)
passed all 15,644 comparisons. Their 1,628 frames were independently replayed.
The six retained Linear native populations, including failed predecessors,
replayed all 264 sessions and 17,283 frames. Component/fill and DAG regressions
are separate explicitly rebound populations; their original expectations are
unchanged.

The result does not qualify source33, original35, arbitrary owner states, an
unrestricted PyTorch module API, or the full rewrite. CPU/F64 Linear, arbitrary
devices, unbounded parameter sizes, arbitrary subclass hooks, and the broader
default-runtime decision remain separate work. The public entry restores new
physical files and never transfers the old files' inode or device identity.
