# Complete portable-constructor historical custody

This immutable capture retains the complete original v1, v2, cached v3, and timed v4 directories, frozen controls, and self-check inputs and outputs. It does not rerun a source constructor, model, compiler, or native application.

The original 24,608,344-byte ZIP has SHA256 67637b6aa7fc6048dd7ef42ccda559d7f7a76c1f18ca3957f68b09734d9a8874. All 398 files (118,451,022 decoded bytes) were read to EOF and checked for ZIP CRC, complete SHA256 and Git object identity. Each original physical identity was rechecked. The archive is represented by 126 complete JSON/base64 parts; INDEX.json retains the exact per-part and member identities.

Historical failures are unchanged: v1 refused before starting the source child; v2 and timed v4 ended with SIGKILL whose cause remains unproven; cached v3 produced the correct complete source package but exceeded the original CPU limit. Partial output files remain partial evidence. The separately identified v5 resource pass is documented by INSTALL_ACTIVE_V5.json and does not rewrite these histories.

The independent custody operation used 30 CPU seconds, 45 seconds wall time, 256 MiB address space and nice 19; actual CPU was 8.527593459 seconds and elapsed time 9.991157578 seconds. These are archive-only bounds and do not replace the source constructor's 10 CPU / 15 wall / 256 MiB bounds.

All part bodies were created as immutable Git blobs and completely read back. A shared V8 reset after part 55 is recorded: metadata for those already completed blobs was recovered from the original full index; subsequent completed blobs were checked against that same index. No remote ref was written by this agent.
