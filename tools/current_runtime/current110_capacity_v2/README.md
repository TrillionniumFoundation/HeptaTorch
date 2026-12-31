# Isolated leaf metadata capacity candidate, v2

This package prepares an isolated candidate for a fresh CI build. It changes the complete body of `u1524_rankn_leaf_state_valid` in unit00 and its identical aggregate-runtime occurrence, then updates the manifest. The production PROFILE and the other 107 source members remain unchanged.

## Exact source relation

The 40 unrolled metadata reads at offsets 344–568 and 584–664 become a bounded loop. The preceding 21 reads remain verbatim. All 61 original reads, their order, modulo-2^64 addresses, OR contributions, and every external trap prefix are preserved. Offset 600 remains included; offset 576 is not added to this region. The original entry, version checks, success/failure exits, and all called helper bodies remain unchanged.

The complete function goes from 12,384 to 6,586 source bytes, 284 to 137 assignments, and 7 to 9 blocks. The whole runtime remains 4,470 functions, with 44,443 blocks and 210,257 instructions. All ABI signatures, exports, complete call sets, the module DAG, the original 14 limits, and the ten protected bodies are preserved.

This is a new candidate. Its function SHA256 is `0d8f60eab66d580a8d8173295ef08f333ee6123252171353238398b9ecd2fbf4`. It is not the lost 6,597-byte v1 candidate. No v1 test count, compiler output, or machine saving is inherited.

## Actual local checks

- Complete original110-to-candidate110 structural verification, including both original all64 source gates, 4,470 whole-body relations, all unit ABI/export/import/call checks, and the three full forward/reverse source changes.
- 4,271 concrete semantic cases, including every one of 64 independent bits in each of 61 metadata words, dtype/shape/version boundaries, and wrapped pointers.
- A symbolic full read-sequence comparison with 61 independent arbitrary u64 results, opaque external state effects, all 61 read trap prefixes, and all 68 complete-function external trap prefixes.
- Thirteen independently typed, ABI-valid bad variants rejected.
- Nineteen private-control boundary refusals, including raised limits, altered whole inverses, unsafe paths, symlinks, existing outputs, and inherited qualifications.
- The exact semantic runner executed its full original checker and preserved all five input identities/versions.
- The final readback helper accepted the complete original captured CI4 machine proof and image and rejected 36 corruptions. That test uses explicitly mapped original ZIP members. It does not simulate a successful new candidate build.

The whole helper bodies are not executed by the semantic boundary model. They are explicitly external functions; the relation preserves their inputs, call order, arbitrary returned values/state effects, and failure prefixes. The unchanged original helpers are fully bound by the source relation.

The new loop increases dynamic assignments in the successful metadata region from 246 to 528. This tradeoff is disclosed. New machine size and runtime performance have not been measured.

## CI sequence

`CI_INTEGRATION_CONTRACT.json` contains exact argv arrays, dependency order, resource policies, and complete output paths. Set `CAPACITY_ASSETS` to this package and use the existing `CURRENT110_CI_ROOT`.

1. `RUN_SEMANTICS.py` runs the whole frozen checker in a fresh evidence directory.
2. `PREPARE_CAPACITY.py` verifies all frozen assets and full inverses, reruns the unchanged original machine64 reader against the genuine same-run baseline native65 output, then creates a private110 package and three private controllers.
3. The private `current110_supervised65.py` freshly compiles every one of 64 units and links the new image. No object is reused.
4. The private `current110_machine64.py` performs every original object decode, complete call-path/stack calculation, source mapping, link-request reconstruction, startup-header check, and whole image validation.
5. `VERIFY_CAPACITY_RESULT.py` joins the actual records, strictly decodes both machine proofs, compares all 128 object bytes, requires the other 63 freshly rebuilt objects to remain identical, and reports the actual unit00/image difference and stack budget.

The original entry/supervisor/machine contain respectively one, three, and six exact identity/count edits. Their complete original functions and classes are byte-identical. Whole endpoint texts and positioned forward/reverse steps are provided.

The native build retains all original14 limits, including the 16 MiB image bound, 64 compiler children plus one linker child, and 120-second per-child timeout. The outer build remains 600 wall seconds, 4 GiB cgroup MemoryMax, Nice=0, and no added CPU quota. Machine readback remains 600 wall seconds, 4 GiB, Nice=19, and no added quota. The existing external systemd driver must enforce and record the resource envelope; these entries do not claim that a process address-space limit is MemoryMax.

The pure semantic checker has its own explicit 60 CPU / 90 alarm / 768 MiB address-space bounds. These are not presented as original native resources.

Each stage needs a separate process. The pure preparer installs the original no-child audit rule; the supervisor subsequently observes its own actual 65 children. Preserve all failure output and use fresh directories. No entry overwrites the active package or old CI results.

## Remaining qualification

A successful result proves an actual isolated cold build and complete diagnostic machine readback. Native application regression, full SOURCE admission, and runtime qualification remain explicitly null. The package does not label an observation-only result as a numerical pass.

The earlier v1 unit00 compile had been observed as exit0 with a 366,184-byte output, but its original PROCESS and output file were not recovered after the executor reset. The later local linking parent exited137; the linker terminal status is unknown. Those observations are retained separately and are not replacement raw evidence. No local relink was attempted for v2.
