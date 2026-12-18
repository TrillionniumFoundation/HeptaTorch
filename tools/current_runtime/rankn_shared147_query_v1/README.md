# HIA public147 query/read for shared F32 gradients

The fixed 3390 runtime rejects a valid rank5 F32 gradient with two private bindings through public147, although public202 reads the same object correctly and the original public53 audit passes. The old generic geometry validator requires the private-binding field to be zero.

This component changes one lookup call in `rankn_command` and adds `ranknshared147_query_lookup`. For public147 query/read actions 2/3, F32 dtype, rank greater than 4 and more than one private binding, it uses the existing complete public-handle and plain-tensor validation. It keeps the original 147 response writer, request bytes and result layout. Every other request goes through the original lookup. All 3,389 other HIA function bodies and every original ABI remain byte-identical.

The complete repaired source has 3,391 functions and 11,117,245 bytes (SHA-256 78c473c0f8fc83999300e5925130d80d4b9c9c5393bb17838b7edad0568c7373). The literal source index lists all four parts. The Python composer reconstructs the same exact source from the fixed 3390 parts and verifies complete global and coordinate inverses before creating fresh output files.

## Actual verification

The source VM executed the repaired query/read on the exact 699,024-byte original failing committed Owner. Both complete 147 responses equal the prior 202 responses with the response opcode retained as 147. All 24 query words, all 16 value bytes and every committed Owner byte match. Original 53 returns 1 and leaves the Owner unchanged. These are 3 actual public calls with 3 original entry attempts.

A separate differential executed 19 requests on each whole source: ordinary tensor queries/reads, existing202 access, bad version/action/reserved words, null/stale handles, and the existing copy/release/alias paths. All 38 complete responses and committed states match their original-version counterparts. The old copy/release rejection for this shared object remains error 9; ordinary training leaf/nonleaf queries that originally rejected remain rejected. This publication specifically repairs shared-gradient query/read.

The original scoped native interface checker validates all 56 call sites in the changed and added functions, preserves the original 18-function support module, and verifies the complete 3,409-node module DAG. A separate typed block review checks every operand, branch argument and return in both edited functions. The full 3,389-function unchanged-body/ABI roster is retained.

These finite source-model checks replay a previously recorded committed state. They do not claim a fresh end-to-end graph setup, Python composer execution, actual native execution, Torch comparison or completion of the PyTorch rewrite. Those qualifications remain HOLD. All original failures and complete execution records are preserved.

To reconstruct the literal candidate on CPython 3.12:

```sh
python3.12 -I -S -B tools/current_runtime/rankn_shared147_query_v1/compose.py --output /tmp/heptatorch-shared147/aggregate.hepta --report /tmp/heptatorch-shared147/composition.json
```

Both output paths must be fresh. Detailed construction, interfaces, requests, responses, state deltas and runnable hosted verification programs are under `reports/rankn_shared147_query_v1/source-v1/`.
