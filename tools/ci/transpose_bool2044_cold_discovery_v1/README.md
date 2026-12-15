# Bool transpose copy: two independent cold builds

This workflow compiles the frozen 2,044-function candidate whose only change from the c068 parent is rankn_transpose_copy_dense. The candidate has 6,413,558 bytes and SHA-256 7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a. The other 2,043 complete function bodies, including the previously repaired typed_autograd217_backward caller, remain byte-for-byte unchanged.

The candidate fixes the noncanonical Bool output bytes identified in the original 72-case comparison. The old failed run, its 480 differences, and its original reference records remain preserved. This workflow establishes new compilation evidence only; it does not establish numerical agreement.

## Execution

Pushes on codex/hia-native-20261210-closure that match the declared paths trigger transpose2044-bool-copy-cold.yml. The inherited manual workflow entry remains available, but this package does not dispatch it. The job has read-only repository permissions and retains the parent's checkout, capture shell, process isolation, artifact upload, and one failed-upload retry. It does not cancel an in-progress run; GitHub may replace a pending run in the same concurrency group.

The workflow first verifies 15 complete source identities and parses the 11 Python modules without importing them. The exact build helper then checks the complete c068 parent-to-candidate inverse with the frozen parser, reads the full 3,545-member fixed archive, and identifies the two compiler/linker executables by complete byte identity.

Two separate fresh output directories each receive 37 new objects and one new link. The original complete artifact reader binds all 117 artifacts, independent receipts, complete tool streams, and full ELF bytes in both builds. The pair step rejects shared artifact inodes and requires byte identity for every bound artifact. A new ELF SHA and size are recorded from the actual output; no old or predicted ELF identity is used.

## Preserved limits

The job retains Ubuntu 24.04, isolated CPython 3.12, a 90-minute job timeout, and the original process supervisor. The helper retains a 1,536 MiB address-space limit, 900 CPU seconds per process, a 64 MiB individual-file bound, at least 512 MiB available disk before staging, and an 8 MiB ELF bound. The backend limits retain 16 parameters, 3 results, 64 maximum objects, and the original stack and link bounds. Partition and cold-build process timeouts remain 60 and 1,800 seconds. No resource or artifact gate is reduced.

## Evidence and later qualification

The archive preserves both complete cold trees, all stage processes, source policies, reports, partial failures, tool copies, fixed sources, and the source archive. The pair report is also printed in full. The artifact ID and digest are required even after an earlier stage fails.

The historical caller2044 report/profile names are retained as the existing interface schema. Each new report explicitly identifies rankn_transpose_copy_dense as the sole changed function and binds the new candidate's complete SHA.

At package creation, no new cold job or native execution has occurred, and the actual ELF identity is unknown. Later 72-case/two-release-order and original four plus twelve typed-autograd comparisons must bind this new image's actual identity and retain all original 17-field checks. This cold workflow does not run Tensor, Torch, or the produced ELF.
