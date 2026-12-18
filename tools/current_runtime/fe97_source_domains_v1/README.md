# Complete source-domain bridge for the original FE97 gate

This package closes the nine explicit source-body differences encountered by the original FE source gate on the fixed FMA image. It retains the original 99 selected functions: 97 aggregate functions and two separately linked rounding leaves. Exactly 88 aggregate bodies remain byte-for-byte canonical800; the other nine require the complete proofs below. It does not change either original 228-byte packet, numeric expectations, full Owner tables, the 84-word promotion tombstone, or the allocation population.

The public API is `source_domains.prove_bodies(source, canonical, support, contract, tombstone, names, *, bind=None, capture_gzip=None)`. All three source arguments are complete bytes. The actual image is exactly 11,117,679 bytes / b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9. The canonical800 image and entire original rng03 support unit are independently checked. The capture remains in its existing repository namespace, at `tools/current_runtime/training_f32_tanh_vjp_fma_full35_v2/evidence/complete-current-source-recovery-v1/complete-constructor-and-FE-bodies.json.gz`; aggregate and linked functions are never merged.

## What is actually proved

- `valid` calls the full original declaration alias with the same arguments, returns every possible old u64 result, and only adds a rank-one read after a nonzero old result. Both opaque-return partitions are checked.
- `typed_descriptor` preserves all six arguments and the entire old alias for the original dtype 0/5/6, rank-one, requires-grad-zero calls.
- `scalar_previous_typed_from_wire` has one complete reversible predicate hunk. Both actual and old pure expressions are false on the unchanged requires-grad-zero domain; the complete branch argument list is unchanged.
- `retained_publish_original` has exactly two whole-file-reversible hunks. Complete actual and old bodies both perform the same sole root write, changing the original temporary root 2 to public root 1, and return the same original Tensor handle.
- `retained_row_release_original` delegates through the complete original alias at rank one, for both live-owned and already-unowned states.
- `gradient_binding` returns the same zero as the complete old body for all 256 possible family values and the three source-derived empty binding fields.
- `to_view_base_release` follows the complete no-view path on the original four zero view fields; the one changed private-base call is unreachable on this domain.
- Both graph and Tensor release prefixes are evaluated for all 256 family values. Every path reaches exactly one complete canonical declaration alias with the original state/node arguments and original opaque result, after only checked reads.

The complete actual rankn geometry is executed: 361 guard steps for geometry, 745 for plain state, and 827 for the GC selector in the initial independent check. Four read-only helper subproofs are separately completed and reused only after proving that they do not read the varying family header. They are not constant-success reader stubs. The current graph-release, Tensor-release and gradient partitions each have three distinct complete execution traces covering all 256 values.

The original `finish_command`, complete collector, queue clearing, graph release and original declaration-alias release ordering are also composed. Two complete symbolic partitions retain both outcomes of the only undecided index comparison. The queue is popped and words 424/432 cleared while live304 and owned240 are still one. Tensor release is entered before the final live304 clear. The Tensor Owner effect at that original boundary is explicitly the original source contract's projection; the original live numeric/Owner predicate must still execute.

## Guard derivation and limits

The full original 12,301-byte bounded guard and 5,380-byte partition reader remain included unchanged. The derived guard has three explicit whole-file-reversible additions: correlated nonwrapping symbolic offsets, concrete nonzero checked u64 division/remainder, and a conservative nonwrapping symbolic subtraction. The derived partition changes only its exact guard locator/identity and report schema. Every execution retains the original 4,096-step, 128-call-depth, 64-leaf and 255-attempt limits. Unknown calls, unproved reader arguments, writes outside the explicitly equal publication trace, and unfinished branches reject.

All 18 corruption controls actually rejected, including an added Owner write, changed original-node argument, forced gradient constructor, broken rank guard, incorrect root publication, an unproved view or gradient, early live clearing, an unproved descriptor census, wrong Owner kinds/handles, an out-of-descriptor read, zero/opaque division, unsound affine assumptions, symbolic underflow/wrap, and an unknown constructor.

Opaque descriptor addresses, handles, indices, incarnations and extent offsets come from the complete unchanged canonical constructor/allocator contracts. No numeric handle, generation or native-observed address is guessed. The complete original descriptor and live T/S/V row relation is preserved; the allowed readers cover only those declared locations.

## Evidence and integration

The actual Primary source-review process completed with exit 0, final full input reread, 99 selected functions, all nine source domains and all 18 corruption controls. Its complete 1488308-byte report is preserved losslessly in `evidence/actual-complete-source-review-v1/complete-report.json.gz`. The review uses the exact physically captured current1006 source export. **The physical full-image/support public entry and the current cold bridge still need to execute in the consumer.** This package grants no native, numeric, whole-PyTorch or old-to-new candidate qualification.

`prepared-fe_routes.py` is a three-edit, complete inverse of the original 10,401-byte FE reader: the entire source proof is delegated to this helper, the original bind callback is passed through, and the old 97-unchanged description is corrected. Its original 17-object cold reader remains intact. The consumer's separately proved current cold bridge must be layered explicitly; do not label the old build layout as the current one.

`independent-i64-constructor-prefix-report.json` is separate: five rank 0..4 / dtype2 / requires-grad-zero cases preserve every original shape/own argument and old return. It proves only that constructor prefix, with no geometry, validity, native or numeric claim.

For independent frozen-capture review, run `run_source_check.py` with `--capture-gzip`, `--canonical`, and a new `--output` path. Add both `--source` and `--support` to run the physical source/support entry. Files are create-only and every recorded input is fully reread afterward.
