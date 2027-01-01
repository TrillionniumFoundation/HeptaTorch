# MOV32 compiler density — complete source checkpoint

This separate compiler-source candidate preserves the frozen compiler, runtime, fourteen application limits, and every historical result.

## Actual work

All 64 actual 88f4 ELF objects were decoded using the original ABI3 instruction decoder: 2,545,733 instructions and 4,570 local functions (4,540 Core plus 30 support functions). The complete 38,777,148-byte census is retained through its strict zlib inverse. Of 65,929 narrowable MOVs, only the 65,894 ordinary source constants are addressed by this patch. The other 35 belong to unchanged Owner inline lowering. The predicted source-constant saving is 329,470 bytes; this is not a new native-image measurement.

The original compiler source was actually reconstructed from 34 fixed upstream files at Hepta commit f33d8da316de8fdf27b504371f1a5310997ff548: complete original ABI3 HIA 490,766 bytes / f76f619d5011f06d2503fff6c6f5433cd60f29931ba3541cc41d8f2a22832e73. Its full authoring and both original ABI2/ABI3 source results match the historical hashes.

Only the original instruction function's constant-emission tail changes. After the unchanged literal and typing checks, unsigned x <= 0xffffffff emits B8+imm32; larger u64 bit patterns retain 48B8+imm64. All other 127 complete authoring and HIA bodies and all 128 ABIs remain identical. New full HIA: 491,392 bytes / 74008f4fbdf48128788ce1403c5db5e4210c4dad349fd4cd1594ff655767dce8, 128 functions / 1,605 blocks / 8,364 aggregate instructions. The original two partitions have 5,645 and 2,719 instructions and retain all per-unit limits.

The independent checker covers all 2^64 literal bit patterns with symbolic bit equality, unchanged registers/flags/memory, the original decoder, 14 updated-source negative controls and one non-pinned positive control. It independently lowers the full authoring source and joins every partition definition/import/signature. Actual CPU 10.024058 / wall 10.135075644 seconds under 60 CPU / 90 wall / 2 GiB AS. Its architectural premise is Intel 64 MOV semantics; relocation rebuilding and new native compiler qualification remain separate obligations.

The exact original compiler-target linker source was also recovered: 284,507 bytes / 64a5d67afaf76c2c236de96da7a8deeaa13a0a5c834131532819d6e336c6d690. Two additional original upstream authoring files and the full fixed bridge capsule are retained.

## Preserved failures

The first candidate source run rejected external module envelopes in the upstream aggregate parser. Version 2 keeps the full typed aggregate check and uses the pinned module-envelope parser with complete body/signature joins. The first proof run failed while serializing byte-valued ABI tokens; version 2 explicitly serializes their exact ASCII tokens. Both original controllers, stderr, stdout, terminal states and full corrections remain in the capsule. Neither failure is relabelled successful.

## Complete custody

The ZIP contains 138 originals plus its manifest. All 46 transport parts were wholly written to and reread from Git. Complete ZIP: 8,952,661 bytes / ef31b9336857f1d0583886e63e4b167fa2d39bda391250f6e0d1a80d1884d895. Every member passed full CRC/SHA/EOF reading and the entire original census zlib inverse was verified.

The independent complete reader passed in 2.200815 CPU / 2.219573919 wall seconds. Run READ_COMPLETE_MOV32_SOURCE_CHECKPOINT.py with --transport <this-directory>/capsule --output <fresh-directory>. It reads every part and original, checks full source inverse and actual-terminal joins, and verifies every decoded census byte; it does not rerun the model or source proof.

No native compiler, runtime/application, full SOURCE, default-runtime or whole-PyTorch qualification is granted here. The existing HIA module mechanism is static exact-ABI linking, not a newly validated cross-image loader. Native HIA compilation remains the producer; no machine-code patcher or increased image limit is substituted.
