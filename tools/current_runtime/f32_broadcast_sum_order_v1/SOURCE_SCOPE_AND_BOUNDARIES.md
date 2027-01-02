# Scoped broadcast-row sum repair

## Observed problem and selected path

The original D5 native case 30 completed all three observations and public53 calls. Its legitimate F32 view has shape `[4,8]`, strides `[0,1]`, and offset 2. Sum returned bits `0x3f800000`; the fixed Torch reference returned `0x40800000`. Complete backward words matched. The old general reduction accumulated all logical elements in a single scalar chain, so cancellation crossed row boundaries.

This patch changes only the existing `reduce` function's failed dense-layout branch for opcode 7. The new branch additionally requires rank 2, shape `[R,K]` with `R>1` and `K>=8`, strides `[0,1]`, and the existing logical count equal to `R*K`. It follows the original successful `valid`, `valid_f32`, tracking refresh, output allocation, rank and dense checks. Unmatched layouts return to the complete old scalar loop. The old result store and `record` call remain unchanged.

The implementation does not extend to column widths below 8, transposed broadcast axes, arbitrary overlapping layouts, other ranks, mean, or F64. Those old paths are preserved. This is a source correction for a defined public-input domain, not an arbitrary damaged-Owner or first-trap theorem.

## Fixed upstream operation order

The complete upstream files are pinned at Torch commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. `TensorIterator.cpp` initializes dimension order as `[1,0]`. A zero input stride makes that pair ambiguous, so the order stays `[1,0]`. The resulting inner shape/stride is `K/4 bytes`, outer shape/stride is `R/0 bytes`; both output strides are zero. `K*4 != 0`, and both dimensions exceed one, so the axes do not coalesce.

`TensorIteratorReduce.cpp` selects serial execution with the actual fixed one-thread setting. `SumKernel.cpp::cascade_sum` selects `vectorized_inner_sum`, because the inner stride is exactly one F32 element and `K>=8` under AVX2. Every row has the same input address. Each row independently computes its vector partials and scalar tail, reduces eight lanes in order, then calls `CastStoreAccumulate` on the one scalar output. The output starts at positive zero. Consequently the required operation is ordered row reduction followed by one ordered scalar accumulation per row, not one flattened scalar chain and not multiplication by the row count.

## Exact private helper derivation

Three new unit19 functions are complete literal clones of the existing `mse_reduce_order_cascade`, `mse_reduce_order_lane`, and `mse_reduce_order_sum`. Their complete original and new texts, all exact replacements and their reverse are in `COMPLETE_PATCH.json`.

Only their private function names/internal calls and their load adapter change. The original dense physical-order adapter is replaced with the existing checked `tget(s,node,index)` for the first logical row. The cloned top-level helper omits the old final add of positive zero: its caller now performs the actual output accumulation, once per row. All vector widths, four-accumulator grouping, cascade levels, tail order and floating additions remain the original complete HIA bodies. All shared helpers remain byte-for-byte unchanged.

For the selected geometry, the first `K` logical indices address the contiguous row at the original storage offset. Every selected outer row aliases that same row. The helper's vector region covers indices below `8*floor(K/8)`; its tail covers the remaining indices below `K`. Thus every private load stays within the already admitted logical input. No input descriptor, storage, reference count, version or graph record is written by the new branch. The original output allocation precedes it, and the original output store/graph recording follows it.

The row loop recomputes each row's ordered value and adds it to the current accumulator. It does not multiply a row sum by `R` or assume associative floating-point addition. The original scope checks and complete original source remain prerequisites; no malformed input testing was used.

## Complete source relationship and qualification

The explicit parent is the recovered b7 source, runtime SHA256 `b7b7e8eba95c1c90fb5e28151e6c174c2e620f8ffa3b40e3dd50635b9d864d3b`. Its ConstantLR and other bodies are retained. Only unit19 changes; its exports append exactly three private helper names. No new external provider or import is needed. All 4,668 original function headers and their order remain unchanged; the candidate has 4,671 functions, 45,335 blocks and 215,201 instructions.

Generation process 9742 actually passed the original 10 CPU / 15 wall / 256 MiB boundary: CPU 1.171598 seconds, wall 1.190367701 seconds. It checked complete runtime/unit forward and reverse transformations and every original header. Its result is source derivation only. The separate complete113 constructor is prepared and syntax-checked but has not been executed; the owner agent performs the final b7 + mean + broadcast composition and original complete64 gate. Root alone performs the new native65/MACHINE and application validation. Neither the old D5 finite passes nor this derivation grants the new candidate numerical or native qualification.
