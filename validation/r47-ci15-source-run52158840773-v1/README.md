# CI15 complete source execution records

This package preserves the complete selected original texts and all 105 original stage records from GitHub Actions run 52158840773, attempt 1, at commit a2a6e58e6d682e1f047d64a0f6122dab4fe7813d. The original thirteen source stages and the leaf and capacity stages all passed.

The original 200,981,733-byte ZIP has SHA256 1037403dfd52b0dee7cb451ea4cd84389e14a7aa8750cbe0356e55b0f6acc955. Full readback checked all 2,860 members, 919,494,704 logical bytes, and 2,858 indexed rows. The 105 control/request/launch/receipt/cgroup/stdout/stderr originals are provided as separate complete plaintext files. The final 110 source/client contents exactly match the frozen capacity source; its physical paths differ.

Every original text has a complete bytes/SHA256 record. Texts larger than 768 KiB are provided as ordered UTF-8 plaintext parts; their full original digest is retained in RECORDS_INDEX.json. The same complete texts are also preserved in a compressed archive. This package does not contain the original ZIP or all 2,860 member bodies; the complete member audit and original ZIP identity are preserved.

Verify or restore the exact record texts:

```sh
python3 -I -S -B VERIFY_RECORDS.py --output /absolute/fresh/directory
```

The reader verifies package membership, every plaintext member or part, one strict base64/zlib stream, all original record hashes, all 105 nested record identities, the original fifteen-stage result, and the final 110-file content comparison. It does not execute source materializers, the compiler, linker, native runtime, Torch, or another CI job.

A separate receipt-readback V1 incorrectly expected a path field inside the observer's request digest. The unchanged original 2,286-byte observer stores only bytes and SHA256. Its failed reader record, complete V1 and V2 source, exact two-edit inverse, and successful V2 readback are all retained. No original CI source, stage, budget, or artifact was changed.

No native behavior qualification is transferred from these source-only results.
