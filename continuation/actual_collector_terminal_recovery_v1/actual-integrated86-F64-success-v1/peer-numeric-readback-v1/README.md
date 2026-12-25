# Integrated86 F64 retained-observation readback

This package reads the already captured successful run 51734103577, job 159929639920, head 765ce98aebd4e467f5ce387bc544fb4a5847dc47. It performs no Actions log/artifact retrieval, native execution, or new test population.

The six terminal parts reconstruct all 2,230,206 bytes. The decoder validates 200 complete UTF8 records and six complete binary records; 117 INDEX_ONLY records and 17 missing roles remain unavailable bodies. Every complete JSON body and JSON-lines record is parsed with the fixed strict-integer codec. All 234 unsafe header integer lexemes and 30 unsafe body integer lexemes are retained as original decimal strings.

## What was independently compared

All 28 reference case files and their embedded report copies agree. They declare the original 46 backward attempts: 34 successes, eight released-graph errors, four version errors, including 22 None attempts. The actual reference wheel reports build d0f2af8b66b20da4baa50644c0cd3f887a2eae2e and version 2.15.0+cpu; it is not asserted to be the frozen source commit 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457.

Each native side has 16 complete after-case files. All 32 files were compared through the original four-field comparable projection: case, status, snapshots, and steps. Every logical and physical value byte string, gradient, layout, version, and lifecycle field in that projection agrees with its reference. All 11 complete precomparison files (A: six; B: five) were independently recomputed and cross-checked. Their union exposes 17 distinct native case results per image, including case27. It does not expose all28 complete native cases.

Case14, float64 scalar-square, has actual gradient x=4 with version1 in both images and reference. Case27, float64 shared-leaf-add-mul, has complete comparison records on both sides: gradient x=4 and z=2, both version0, matching reference. Its standalone case body is INDEX_ONLY, so no standalone cleanup evidence is reconstructed.

The four original before cases retain exact TypeError 'retain_graph must be bool', zero new frames, matching reported before/after Owner identities, and recorded eight-table zero cleanup. All32 complete after-case files also record eight zero tables. Raw Owner blobs are unavailable; this reader does not reconstruct or independently audit that memory.

Twenty complete supervisor receipts show exit0, stream EOF, no cleanup errors, and no surviving tracked descendants. Nineteen stdout and all twenty stderr bodies are complete; the reference-preparation stdout remains INDEX_ONLY. Seven complete native transport reports are cross-bound to the same reported 16,236,544-byte binary SHA256 108730aa4f4e899e5c0f3c610976f0e44ed6d0e217c634da9b77120c765bad15. The linked image bytes and full cold build reports are not read here.

The existing installed SOURCE21 and three smoke cases remain separate observations. All three finite value/gradient byte strings and their complete request/response streams were verified, using the existing per-frame identities. No Torch call is claimed by those three smoke cases.

## Boundaries and replay

The original runner reports 28/46 PASS for both images. Its full native reports and stopped-replay bodies are INDEX_ONLY; that whole-population assertion is reported evidence, distinct from the 17-per-image complete results independently compared here. No qualification is transferred to 4395, 4396, frozen31a CPU, Heaviside52, or power111.

The reviewer previously authored integrated source composition and the earlier one-literal smoke caller repair. This package is a separate readback of actual retained evidence; it does not present those earlier changes as independently authored work.

Invoke `Function(entryRaw)()(IO,H)` with replay.js. Its 5,944 readback checks consume 16 complete immutable Git objects totaling 2,505,578 bytes and require the generated finding to equal the sealed findings.json byte for byte. All original raw payloads remain available through the pinned capture/terminal parts.
