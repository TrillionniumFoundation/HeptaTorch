# Native rank-N index_select: actual execution on the complete successor

The complete **1,434-function / 27-object HIA runtime** implements opcode 154
over the unchanged comparison1421 parent. Two independent fresh native builds
produced the same complete source and executable. Selection, tensor allocation,
strided addressing, Bool copy routing, result construction and rollback execute
in HIA machine code.

| Identity | SHA-256 |
| --- | --- |
| Complete HIA source | `277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7` |
| Actual executable | `69c5f7e735139a2eaef0c27834c37f565bd31b8e555b4bc095b5ad757cdafad7` |
| Main Torch observation stream | `1c59909bd46cf7fbc595dab31ed7af4c29cbf8fb11fe199b4e659cd0ba1c8488` |
| Supplemental Torch observation stream | `46264e2f61b8f322406db1adf6f078c3fd00f4e01420f594eeadd93b341589bc` |

## Completed gates

| Actual execution | Population and result | Original report |
| --- | --- | --- |
| Main selection matrix | 3,948 cases: 2,676 successful results and 1,272 expected refusals; 11,968 frames | [Native](reports/main-native.json), [independent replay](reports/main-replay.json) |
| Bool-copy / ordered-overflow supplement | 346 cases: 334 successful results and 12 expected refusals; 1,049 frames | [Native](reports/supplement-native.json), [independent replay](reports/supplement-replay.json) |
| Selection controls | 12 alias/release lifetimes; 119 ordinary and 37 resource frames; six actual allocation failures under 24 MiB and six same-process recoveries | [Native](reports/controls-native.json), [independent replay](reports/controls-replay.json) |
| Inherited complete I64 comparison matrix | 2,566 pairs, 15,396 fixed Torch calls, 8,491 frames and 82 native processes; full original numerical/layout/rollback predicates retained | [Native](reports/inherited-compare-native.json), [admission](reports/inherited-compare-admission.json), [independent replay](reports/inherited-compare-replay.json) |
| Inherited comparison allocation supplement | Six actual failures and six recoveries; 11 frames and 4,194,144 complete rollback bytes | [Native](reports/inherited-resource-native.json), [independent replay](reports/inherited-resource-replay.json) |
| Inherited finite legacy coexistence | Three contexts, 423 frames and 1,494 checks; comparison with the fixed 1317 baseline and 18 shared numerical observations | [Native](reports/inherited-legacy-native.json), [independent replay](reports/inherited-legacy-replay.json) |
| Fresh native builds | Two complete independent builds, each with 27 freshly compiled objects and one successful link; identical final image | [First](reports/cold-build-one.json), [one-command second](reports/cold-build-two.json) |
| Registered source profiles | All three source profiles and refusal of existing output, unknown profile and incorrect native tool | [Source-only report](reports/source-profiles.json) |

Independent selection replay reads all 4,294 reference cases and original native
frames. The main run retains physical snapshots for 222 successful results; the
supplement retains all 334 successful physical results. The observers check
physical output and unchanged inputs for every native case, while the retained
snapshot counts are reported separately. Main and supplemental readers examine
2,281,614,336 and 742,363,488 complete Owner bytes respectively. Ten damaged
selection-response controls and eight damaged inherited-comparison controls are
rejected by their semantic readers.

The original comparison reader's `recovered_previous_execution` field describes
replay of an already recorded execution. Here that execution is the new 1434
run, bound by its original report hash and successor admission. Its preserved
`allocation_pressure_gate_complete:false` belongs to the matrix; the separate
resource report contains the actual pressure and recovery gate. No old report
was rewritten to change these fields.

## Reference and failure custody

The new references actually ran CPU Torch `2.15.0+cpu`, build
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, under AVX2. Before/after hashes of
three loaded package members match the fixed official-wheel inventory. This
limited identity check does not establish complete installation or pip/PEP610
custody. The original35 reference-provenance requirement remains independent.

The initial 1431 candidate's noncanonical Bool failure is preserved as
[a failure](reports/initial-failure.json). Its actual original frame and earlier
image are retained; a complete contemporaneous producer snapshot is missing.
Later source snapshots are not represented as that original producer. The
corrected candidate also repairs ordered uint64 dimension-product overflow
before a later zero dimension. See the [test explanation](../../tests/rankn_index_select/README.md)
and [operation contract](../../tools/current_runtime/rankn_index_select_v1/PROTOCOL.md).

## Publication and reproduction

This increment includes the actual small reports byte for byte, with their
identities in [small-reports.json](small-reports.json), plus all new production
and test source. Complete raw build, frame, Owner and reference records are
being packaged separately; these small reports do not substitute for them.
`verify_archive.py` is the strict record verifier for that archive and requires
its manifest and archive bytes before it can run.

Select the explicit `index_select1434` profile in the
[one-command builder](../../tools/current_runtime/rankn_current/README.md).
The [selection suite](../../tests/rankn_index_select/README.md) gives direct
native and independent-reader commands; the
[inherited successor gates](../../tests/rankn_successor/README.md) explain their
exact admission changes. Existing defaults remain bound to their own qualified
identities.

This closes the listed bounded CPU no-gradient I64-index interface. It does not
close Int32 indices, gradients, out variants, accelerator support or the full
public declaration. The original **35 groups / 16,365 cases plus F64
1,124 cases / 1,175 sessions** have not been completed on this successor.
Whole-PyTorch acceptance remains **HOLD**, with fixed full-contract denominators
of **2,590 native declarations, 688 derivatives and 17 system contracts**.
