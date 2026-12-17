# Direct-leaf rank-N F32/F64 matmul autograd

This component extends the exact 3,128-function runtime with 76 functions and
15 complete, bounded original-function changes. The resulting runtime has
3,204 HIA functions. It implements a matmul whose operands are ordinary
floating leaves or plain tensors, with at least one operand of rank 5–64 and
at least one operand requiring gradients.

The numerical implementation executes in the native HIA image. Python authors
the HIA source and observes the public protocol; it does not calculate the
native outputs or substitute a VJP for native execution.

## Public behavior

- Opcode 32 creates the selected matmul graph. Existing no-autograd and other
  matmul dispatch paths retain their complete original fallback bodies.
- Opcode 57 performs backward with an explicit same-shape seed, or an implicit
  seed for a single-element result. Retain-graph reuse, gradient accumulation,
  saved-version checks, and released-graph refusal use the original semantics.
- Opcodes 91 and 92 obtain and clear the gradient binding. Public gradient
  identity, multiple public references, and holding a gradient after clearing
  its binding are preserved.
- Opcode 202 query/read/drop accepts the exact new graph and gradient states.
  Its original action 1 and action 5 bodies remain unchanged.
- Opcode 53 runs the original complete eight-table, reference, extent,
  gradient, dtype, geometry, and graph audits. Only precise node/descriptor
  admission callsites gain the full new-family predicate followed by their
  complete original fallback.

The global `public_node`, `private_tensor`, parent enumeration, edge counts,
Version primitives, and graph collector remain unchanged. A released public
plain parent is retained only when a fully selected new matmul graph has an
actual incoming edge to it. A shared leaf contributes two graph edges and one
gradient object.

## Layout and signed zero

The implementation follows the fixed Torch source commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` for matmul fold selection, the
column-major MM backward specialization, and the gradient layout contract.
It distinguishes a foldable leading view, a forced contiguous fold, a
transposed right-hand fold, and the broadcasted BMM route. Singleton strides,
zero strides, empty dimensions, and gradient Version increments from a
contract-preserving copy are included in the observed cases.

The fixed CPU reference preserves the product's negative zero for folded MM
with contraction dimension one. Its MV and BMM routes start from a positive
zero accumulator. Sixteen independent reference controls select that narrow
forward branch; the existing point kernel remains the fallback. The analogous
GER backward branch is likewise distinct from a matrix reduction.

## Exact qualification

Source: 10,443,083 bytes,
`95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188`.

Native image: 11,927,552 bytes,
`b5ae497d963ff0d4e66759c7c88871d9c67ff1becdb8d83788cb98ca2e9c2237`.

| Actual check | Result |
| --- | --- |
| Two independent cold builds | All 187 products byte-identical; both processes exit 0 with complete stdout/stderr EOF |
| Main 90 cases versus fixed Torch | 9,072 fields, zero differences; 3,744 native frames and 7,488 complete Owner endpoints |
| Additional 16 K=1 controls versus fixed Torch | 1,584 fields, zero differences; 660 native frames and 1,320 complete Owner endpoints |
| 12 lifecycle/refusal/allocation boundaries | All pass; 226 native frames and 452 complete Owner endpoints |

Every numerical case observes inputs, output, first gradients, repeated
gradients, and held gradients after clearing. Comparisons include complete
logical and physical storage bytes, dtype, shape, strides, storage offset,
storage size, Version, requires-grad, leaf status, and view status. Each case
also performs native audits with the live graph, bound gradients, released
saved state, and cleared gradient bindings.

Both reference runs retain the original eleven fixed-Torch predicates in the
same process before the added observations. All 17,467 private files and
12,567 official members pass the original custody check before and after.
The original failed 38-case join, the later four forward-zero differences,
and the singleton-stride observer failure are retained as failed evidence.

For each dtype the allocation boundary uses ordinary public tensors to leave
space for the rank-six gradient geometry and storage but no 112-byte context
extent. A lower soft address-space limit admits a normal same-size transaction
and prevents the subsequent growth attempt. The actual backward returns 3;
the complete original Owner bytes and mapping remain unchanged. Restoring the
original limit lets the same graph's backward succeed. The allocation phase
is inferred from the observed complete free-extent table, the unchanged
first-fit allocator, and the complete contribution call order. No internal
allocation trace is claimed. The original transaction drops a failed trial
Owner on both retry and terminal failure.

## Reproduction

From this source directory, with the exact original 3,128-function aggregate:

```sh
python3 -I -S -B compose.py --parent /absolute/path/to/aggregate.hepta --output /new/output/directory
```

The producer validates every input in `source-index.json`, reconstructs and
pins the preceding 3,166-, 3,186-, 3,196-, and 3,198-function sources, checks
every changed SSA body and call arity, and reverses all changes to the whole
original aggregate. The qualification scope and complete source report are
under `reports/rankn_leaf_matmul_ad3204_v4/`.

## Remaining scope

This is qualification of the explicit 106 finite numeric cases and 12
boundaries on the pinned image. It does not establish full PyTorch coverage,
all floating-point inputs, arbitrary computed high-rank DAGs, differentiable
high-rank views, higher-order gradients, Half/BFloat16 autograd, nonzero
high-rank gradient assignment, or the separate opcode 58 partial-derivative
command. Those domains require their own implementations and actual checks.
Results do not transfer to another combined image merely because it compiles.
