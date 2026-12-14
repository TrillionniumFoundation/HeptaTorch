# Nonoverlapping input geometry materialized VJP: opcode 209

This additive HIA component extends the frozen 1923-function runtime. The existing opcode 207 is unchanged. The request is eight u64 words: `[209, 1, 1, base, view, incoming_gradient, 0, 0]`.

## Contract

All operands are admitted noAD tensors of the same F32, F64, F16 or BF16 dtype. View and incoming gradient shapes must match exactly. Base and view must share the actual Storage and Version identities. Rank is inherited from the native rank-N descriptor contract, up to 64.

For nonempty operands, both base and view must pass the inherited conservative nonoverlap proof. This admits noncanonical base permutations, holes, storage offsets, and arbitrary singleton strides. Incoming gradient layout may be contiguous, transposed, gapped or expanded. View addresses outside the visible base domain contribute nothing; base addresses absent from the view receive positive zero. An empty base or view is accepted before the nonoverlap checks because the derivative is empty or zero. Nonempty overlapping input or view layouts remain refused with status 7, including conservative maybe-overlap layouts whose particular addresses happen to be unique. Shape/dtype/alias mismatch returns status 2; invalid handles return status 1.

The output is an ordinary independent noAD tensor with canonical C strides, offset zero, exact logical storage size, version zero and one public reference. The actual-reference operation is explicitly:

```python
raw_gradient, = torch.autograd.grad(view, base, grad_outputs=incoming)
materialized = raw_gradient.contiguous().clone(memory_format=torch.contiguous_format)
```

The explicit memory format is part of opcode 209's contract: a default clone can preserve noncanonical singleton strides even when `is_contiguous()` is true. This does not change opcode 207's existing reference producer or its declared support.

## Native algorithm

Admission runs before output allocation. `rankn_copy_contiguous` allocates the canonical independent output. For nonempty operands, a temporary plan holds active view axes in descending stride order, with each axis's extent and incoming-gradient stride. Conservative nonoverlap guarantees every active stride exceeds the entire lower-stride span, so descending division recovers the only possible coordinate tuple. Each base logical address is projected into this view geometry; a nonzero final remainder or out-of-range coordinate means the address is absent. Present values are copied as raw typed words, preserving signed zeros and NaN payloads without floating-point arithmetic. All unmatched output bytes are zeroed.

The plan uses at most `8 + 24 * view_rank` bytes, is released on success, and is covered by the inherited transaction rollback on failure. Work is `O(view_rank² + base_numel * (base_rank + active_view_rank))`. No address-sized storage span is allocated.

The composer requires the complete frozen 1923 source SHA256 `3a508ab004dce02a864f64d5ec6c07dcd215d7a9c9a3c013310de8065bf998b4`. Additive successors require `--baseline`; all 1922 original non-dispatch functions and the complete original dispatcher fallback remain byte-identical. The new component adds seven functions and one dispatcher fallback, giving 1931 functions when built alone.

## Qualification boundary

Run the strict reference collector and native gate in `tests/rankn_as_strided_vjp_geometry_v1`. The test source includes 2860 literal input cases, 2836 admitted and 24 explicit deferrals. It retains all 1310 original opcode 207 recipes, admits 16 formerly deferred geometry cases, and includes four full uint16 sweeps. The native gate checks exact actual-reference output bytes/metadata, source immutability, full live ownership population, complete Owner rollback and released-root retention.

This is a numerical materialization primitive. It does not implement automatic autograd graph/history integration, overlap reductions, arbitrary PyTorch operations, or closure of original fill autograd cases 36–39. No finite test suite establishes full PyTorch replacement.

The implementation was reconstructed after an execution-environment reset. Build, reference and native qualification must be regenerated for these exact source bytes; no lost or interrupted result is claimed as current evidence.
