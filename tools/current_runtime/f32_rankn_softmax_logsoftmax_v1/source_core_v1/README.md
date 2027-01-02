# F32 rank-N Softmax / LogSoftmax source core

This delivery preserves the complete implementation and original SOURCE results for candidate 1d83b101433dbbba59b1025f30b4abb864eafecbb09331f78d85c81b6476958b. It is a source-only checkpoint, with all 64 units and all 113 package inputs checked under the original SOURCE resource envelope.

## Implementation

The new public record is opcode 63329, version 1, explicit signed axis, operation 20 (softmax) or 21 (log_softmax). Its scope is F32 rank 5 through 64, requires_grad=False, dtype omitted or F32, at most 262144 logical elements. It reuses nine complete low-rank numerical kernels as private clones with rank-N geometry access, adds six private helpers, and changes only the first dispatch callee in the existing command body. The layernorm interface has 231 declarations including externals; unit28 remains at 256. All original 14 limits remain unchanged. No backward or general PyTorch qualification is asserted.

The source result is 4771 logical functions, 46204 blocks, 220003 assignments, 64 units, 4801 physical definitions, and 28467 imported call occurrences. The complete client edit changes only _functional.py; the other 15 client files retain their parent bytes.

## Original process identities

The first SOURCE job 1a2d7f088e4-2493-3315 failed the strict unique-old-client-anchor check before package creation. Its original request and exact service start/read/status text are retained. The revised SOURCE job 1a2d7f46c7c-2493-3357 passed with exit 0 and both streams at EOF under 10 CPU seconds, 15 worker wall seconds, 20 outer seconds, 256 MiB, and nice 19. The final source gate is not a native, VM, or numerical test.

The separately preserved draft v2 request had incorrect parent result-v2 paths and was never executed. Its complete forward/inverse correction changes the parent to the exact a834 result-v1 paths while retaining the new candidate output and stable key.

## Complete custody boundary

The original capture job 1a2d7f974aa-2493-3399 passed. It independently decoded all 82 original files (14318933 bytes) from ZIP 1d8f4b4be222a9bfad15bd138e470da7981da4ac068a5d27a706677779f4e649, 2727598 bytes. The original capture index and process output are included here. The 14 ZIP transport parts and large full-package/runtime/census relations are not payloads in this core ledger; their whole-Git transportation/readback is pending separately. Computed content identities in REPORT and INDEX are not represented as individually uploaded Git blobs.

The archive is not a standalone 113-file package copy. Full source reconstruction uses the exact a834 parent and the complete recorded inverses. Native65, MACHINE, image capacity, and fixed24/72 application evidence have separate identities and are not inherited from this SOURCE result.
