# Integer classification HIA candidate

## Current endpoint update

The canonical current110 aggregate `38eeb5ad…` already contains both exact after-bodies in this historical package. The [current complete source binding and actual original-model replay](../current110_integer_classification_v2/README.md) verify all 22 bodies and reproduce the entire original proof byte for byte. The old `8dda68d…` baseline below remains historical; current original731/original1068 native qualification is the remaining work.


The current native opcode60027 classification path rejects constructible UInt8, Int8, Int16 and Int32 tensors at the shared mixed-comparison dtype gate. Its layout dispatcher also routes these dtypes to the Half path. This candidate admits runtime dtype codes9 through12 locally in `rankn_typed_classify_common_tensor` and selects the existing integral layout in `rankn_typed_classify_layout`. The shared mixed-comparison helper is unchanged.

Exactly two HIA functions change. The full runtime and their two owning units are updated consistently, together with six manifest metadata leaves. Root independently read all110 files from the exact original source archive, replayed all four file edits, checked every resulting file, and reversed every change back to the original bytes. The other106 files are identical. All4470 definitions and64 units remain, with no new helper; the candidate adds two blocks and18 instructions.

The bounded source model records2646 admission cases,171 layout cases,12 arbitrary integer payload paths,21 complete dtype-reader cases,36 allocation/error cuts,108 full byte-fill cases and14 semantic mutants. The model and its explicit cuts are retained; actual native and reference comparison are pending.

The original native image has4096 bytes of remaining room below the unchanged16MiB cap. Actual recompilation, all14 machine limits and full stack verification remain required. This candidate is separate from the graph-inspection Python client change until both have their own checked execution results.

The root checker preserves its two initial preparation errors: a Python literal generated from a JSON boolean, then incorrect assumed unit indices. The final checker pins the two named original units at their observed positions8 and9 and passes all110 original/candidate byte checks and full reversal. Production HIA bytes were unchanged by these checker corrections.
