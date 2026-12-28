# Retained-gradient 93: completed three-function source gate

This additive package preserves the frozen proposal in tools/current_runtime/complex_tocopy_retained_gradient_r47_v1 and its earlier model failures. The original 40-file package is unchanged.

The source gate actually exited 0 in 9.761435374995926 seconds under observed systemd RuntimeMax 180 seconds and MemoryMax 2 GiB. Full supervisor, observer, request, launch, live cgroup, unit, stdout/stderr and persistent-PTY records are included. This was a new local source execution, not an H-job replay.

## Exact scope

Parent: complete 41fa index, 38,745 bytes, SHA256 41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0. Only retained_enable, normalization_cast_assign_r46_v1 and normalization_cast_add_into_r46_v1 change, in scan28 and normalization-high. All 28 clients and other 4,452 functions are unchanged. The sole new module edge imports the existing complex gradient addition helper into normalization-high. There are no new functions.

Actual counts: 4,455 functions, 44,701 blocks, 211,351 instructions, 25,289 external calls, 64 units. Delta: +10 blocks, +45 instructions, +11 external calls. Original 64-unit/14-limit/ABI/DAG checks passed. Full declaration uniqueness and original native SSA checks passed for 4,455 aggregate and 4,483 unit definitions; maximum slot 2,047 remains unchanged.

The unchanged independent and bounded-model programs ran again and produced byte-identical original proofs. These synthetic caller-contract controls do not establish native Owner or numerical behavior. Cold/native remain null; no original 318/48/3043 score is transferred.

## Source entry

Run python3 -I -S -B <package>/source/SOURCE.py --base-assembly <complete41fa/candidate> --base-index <package>/source/PARENT_SOURCE_INDEX.json --output <fresh>.

The assembly path is explicit, but all 82+14+14 files must match frozen content. Supply the packaged raw parent index unchanged. SOURCE.py is identical to the successful actual invocation. It forbids children/network and does not call compiler, linker, Torch or native code. The preserved supervisor enforces cgroup budgets; these are not Python address-space limits.

## Records

Ordinary records are complete original text. Concatenate the base64 parts listed in records/COMPRESSED_PROOFS.json, decode strictly, and verify compressed/decompressed hashes to read the original complete SSA and declaration proofs. Their JSON was not rewritten through floating-point decoding.

The 10,993,185-byte complete110 inverse remains at the original host path pinned in the handoff; it is not embedded in Git. The source gate generated/read back it. A second read-only collector decoded all 68,490,608 bytes, checked every before/after entry and all 110 actual outputs, and reread 128 original inputs totaling 34,414,603 bytes. Complete collector controls/actual output are in readback/. The preserved source entry regenerates that inverse for an exact parent and fresh output.

Historical execution controls retain historical paths and unit identities. Do not replay an existing unit. A composition needs its own source gate and cold/native qualification, with original populations and limits preserved.
