# d690c378: complete standalone source, fresh native65 and MACHINE64 custody

The exact d690c378 source has 4,634 functions, 45,035 blocks and 213,152 instructions in 64 units. The active MOV32 compiler and linker, all 14 original caps, 600-second native/machine wall limit, 120-second per-tool limit and 4 GiB address-space limit remain fixed.

The sole new native session 48631 compiled all 64 objects and linked once, exited zero with both streams at EOF, and completed in 91.39399149100063 seconds. Its image is 16,666,624 bytes, SHA256 94049df15eb5ae195a4a80b721fff2d0c15fb86a32bb6c10a59e0e2403f9943d; the 16 MiB image cap leaves 110,592 bytes.

The sole MACHINE64 session 59835 passed with 27,264 imported calls and a complete 467,600 + 4,096 = 471,696-byte stack bound. Whole-wait CPU was 6.135846 seconds and wall time 6.391725309003959 seconds. The full zlib proof is 421,644 bytes / ab3185663590cae7081c0e5dd2fe4e5184801fa8569c2cc2fce138e2d262144a; its complete decoded form is 4,146,533 bytes / eccfd82f7ee550e16905ec489afd022b1ff83e8a26d9b483b6a8240cde58e51d.

The fixed original snapshot contains 379 files totaling 131,455,413 bytes. It retains all 204 original native files, all 113 candidate files, both tools, complete source-gate records, 116 native input roles and 326 MACHINE input roles. Original JSON, including 64-bit timestamp values, is preserved as bytes. The ZIP has 381 members including its manifest and input bindings, 132,274,776 decoded bytes, and is 24,054,103 bytes / 3b6b33c4336fa19fa7c9ac0b0cb3e1b8d6879306e94a1b3829a86146cac3fc22. Its complete canonical transport has 123 parts.

Capture session 59025 passed at 23.221588 seconds whole-wait CPU / 23.5979517030064 seconds wall. Independent restoration session 82112 passed at 6.681222 seconds CPU / 6.76080393200391 seconds wall, checking every complete part and member, CRC32, SHA256, Git SHA, raw DEFLATE EOF, mode, original role joins, all65 terminals and the entire MACHINE proof. Both retain the original 60 CPU / 90 wall / 512 MiB / nice19 custody limits. No archived controller, native executable or model was run during custody.

Two prior custody failures remain complete: snapshot v1 expected stdout.bin/stderr.bin where the actual source wrapper wrote stdout/stderr; capture v1 supplied the MACHINE expected-count schema to the stricter PROFILE count comparison. Exact v2 binding-only inverses fix those two mismatches. The original native and MACHINE results were never rerun or rewritten. A preceding preparation copy used a nonexistent wrapper filename; its two completed controls and the exact corrected copy source are also recorded.

All native and MACHINE results are local components. Aggregate cgroup enforcement, original SOURCE/Core admission, default-runtime qualification and full PyTorch equivalence are not asserted. Later application observations have separate identities and are not inherited by this custody ledger. The /tmp original native tree remains read-only for the active application owner.

Run RESTORE_COMPLETE_ORIGINALS.py with --transport pointing to the complete custody transport directory and --output pointing to a fresh directory under the recorded 60/90/512 MiB wrapper. It reconstructs all 381 members without executing captured code. Original physical identities are recorded, never attributed to the new restored entities.
