# Read-only tensor metadata preserves the retained gradient of an existing graph

## Implemented source change

This layer changes one call in the complete `inspect_command` body: opcode 13 keeps the existing `resolve_handle` and `public_node` validation, then delegates to the original metadata writer. It no longer calls `to_view_public`, which rebuilds differentiable-view history. The metadata payload contains rank, element count, requires-grad, sizes, strides, storage/version identities, version counter, offset and storage size; it has no grad-fn field.

All other 1,062 parent functions are byte-identical to the sealed 1,063-function parent. In particular, actual view refresh still removes/moves the old retained hook, and successful leaf requires-grad changes still call the original `to_view_sync_requires`. The new layer is independently reversible to the complete parent source.

## Actual failure and reference diagnosis

The original 1,092-case mixed run on source `272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14` completed cases 0–803 and failed case 804. All 732 matrix cases completed, including the exact 244-case ownership/layout diagnostic subset. This is a partial producer result, not a complete 1,092-case qualification or independent readback.

Case 804 mutates the leaf root after building `LogSigmoid(Tanhshrink(input_view))`. Its input view has shape [2, 1, 3] and strides [1, 100, 2]. Backward succeeds, but opcode 91 returns zero for the retained input gradient. Recorded frame 514 shows opcode 13 rebinding the old Tanhshrink parents to a private history node. The public Tensor table retains its enable bit; the private history node has no retained-target role.

An independently admitted actual run on the old 1,052-function source reproduces the same missing input gradient. This is an inherited metadata/history defect, not a new 1,063-function regression. Its diagnostic coordinator exits zero because it records the expected failure; the original frozen numerical gate remains FAIL.

The same run admits the pinned real PyTorch, passes all eleven provenance checks, and checks all 12,567 installed wheel members before and after. Its fresh complete case-804 reference equals the original recorded reference. Five real reference probes distinguish the required semantics:

| Action before the old backward | Input gradient from old graph |
| --- | --- |
| Only ordinary metadata reads | Present |
| Explicit `grad_fn` read | Absent |
| Explicit `grad_fn` read, then `retain_grad()` again | Absent |
| New forward through the same view | Absent |
| New forward, old backward, then new backward | Absent after old backward; present after new backward |

Therefore the fix is limited to metadata inspection; it does not globally preserve hooks across real history refresh.

## Completed source checks and remaining native checks

The full parent-to-original800 inverse has passed with 703 complete bound source inputs. Actual HIA dispatcher interpretation checks 1,548 input combinations and the full SSA/branch ABI. Thirteen damaged complete sources are rejected by both production source readers: 26 refusals.

`metadata_gate.py` freezes the unchanged original case804 gate with complete Owner equality around every successful opcode-13 read. It also declares actual-reference requires-grad toggle checks, invalid/stale metadata reads, and mutation-plus-invalid-read packet rollback. These runtime checks are pending on the final combined 1,083-function ELF. No standalone cold build or native numerical qualification is claimed for this source layer.

The preserved investigation archive contains the complete old1052 targeted run, its five reference probes, all source snapshots/custody records and native streams/Owners, plus the original1063 failing child and its referenced Owners. It does not claim to contain or qualify the whole original1092 run.
