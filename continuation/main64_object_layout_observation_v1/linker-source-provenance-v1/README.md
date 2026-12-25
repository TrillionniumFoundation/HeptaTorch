# Fixed Image16 linker source provenance and rejection routes

This package supplies independent follow-up source evidence for the original linker with 450,560 bytes and SHA-256 `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. It leaves the published `link-layout-diagnostic-v1` reader, its inputs, all runtime code, all fourteen builder limits, and all workflow paths unchanged.

## Exact source, rather than a replacement linker

The Image16 source package and historical reports are located in the immutable HeptaTorch commit `dd358f8830c275a67e1dd5f7343f7ab0da7e3e64`, tree `5315f5913f11a2f9229d43cd920b3866fa663fa1`. Selected original paths were checked against that tree. Byte-identical small-file aliases are retained under `origins/HeptaTorch-dd358/`.

The bootstrap checks the separate Hepta authoring checkout at exactly `f33d8da316de8fdf27b504371f1a5310997ff548`, tree `378bc0dc613befc7006f1514bd2229357ae0d07c`. The complete fixed authoring contract, native-filter template, and linker generator are retained under `origins/Hepta-f33/`; both generator-file SHA-256 values match that contract. No latest-main linker was substituted.

The exact Image16 helper changes nine SSA constants in three of the original 44 complete HIA functions. Its complete forward transformation produces 307,129 bytes with SHA-256 `cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c`. All 44 complete ABI headers and the other 41 whole function bodies remain identical. The reverse transformation recovers the entire 307,121-byte predecessor, including its envelope and function order. Relocation bitmap references move together into [16 MiB, 32 MiB), outside the inherited lower workspace.

The complete eleven-literal bootstrap derivation and its reverse produce 11,826 bytes with SHA-256 `a548f0c29660ddf14cf75b7c2345313315d793c78d246e4ab3a3eeadba644ac5`. The original four compile/link subprocesses, their environment, and their 120-second limits remain in the source. The original bootstrap-prefix reproduction still uses its original bounds; the new tool filter uses 32 MiB input/output and workspace, with an 8 MiB guarded stack.

The separate guarded-filter substitution is reproduced from the fixed upstream template and the original `tools/stack_budget/startup.py`. Its entire 3,085-byte authoring body has SHA-256 `14177eb5506202d86337f904a8c012c6f744b5551f7c98ccaa372684d885f8f5` and reverses exactly. This is the linker executable's syscall/return-status wrapper. The entropy application's owned-session startup is a different source file and is not used as its exit-status decoder.

## What exit 2 can mean

The fixed source contains two distinct capacity rejection routes.

| Stage | Complete source location | Returned HIA value | Filter exit |
| --- | --- | --- | --- |
| Allocated section accumulation | f1 / objects, b67–b68; propagated by f0 b24–b25 | objects returns 0; f0 returns 0xffffffff | 2 |
| Final data/image extent or output buffer | f0 b26–b31 | 0xfffffffe | 3 |

For each allocated section, f1 selects the writable or nonwritable cursor, aligns it, and checks `out > 16777216 || extent > 16777216 - out`. Failure returns zero. The caller converts that zero into the same invalid return used by other validation failures. The fixed filter compares 0xfffffffe first; other unsigned return values exceeding the output buffer, including 0xffffffff, map to exit 2.

Therefore exit 2 does **not** exclude a section-allocation image-capacity rejection. It also does not prove that this was the cause of an observed failure. No actual observing build report or ELF was consumed here.

The complete source also rejects malformed ELF headers, section ranges or alignments, noncanonical nine-section layouts, invalid interface records and imports, unsupported entry ABI, invalid stack rows or call graphs, and invalid relocations or machine-call evidence. The finding pins their complete authoring/HIA function bodies and includes exact source anchors. It does not attempt to identify one of these causes from the exit number alone.

## What the existing observer can establish

The observing builder records the complete object identity, ELF header, every section header, exact decimal u64 values, allocation flags, section payload hashes, interface/stack header words, and fixed-inspector facts. These fields can support header, offset, extent, and ordered allocation comparisons against the original source.

For a canonical module, only section 1 is allocated, with flags 6 and alignment 16. Conditional on the original canonical checks, the nonwritable cursor starts at 4,096, advances through the objects in request order, and the final image boundary is aligned to 4,096. Raw object-file sizes are not the allocation sizes. This package performs no actual size calculation and treats no proposed image size as an observation.

Header summaries and section hashes do not expose complete symbols, signature records, relocation payloads, stack matrices, or machine code. They cannot replace those bytes for independent verification of the corresponding source predicates. Observer-error branches retain their original meaning.

The builder's existing stack gate occurs before the link invocation. The child exit/stderr gate occurs before the builder's own output-image-size gate. All fourteen original limits are compared as complete source literals and retained unchanged.

## Historical binary provenance and its limits

The complete 275,354-byte historical `cold-pair.json` contains two identical 440-entry artifact-descriptor maps and reports four native compile/link processes and 415 inputs per build. Both reported native identities match the exact 450,560-byte lock. Its descriptors for `linker.hepta`, `compile-entropy/input.bin`, `derived-build.py`, and `bootstrap-startup-authoring.txt` match the complete sources independently reproduced here. The final `link-entropy/stdout.bin`, `link-entropy/tool`, and named product descriptors all match the lock.

These are checks of a complete historical report and its metadata bindings. This task did not re-read its 440 raw products/input snapshots, run its compiler/linker, or read the native binary. Existing capacity reports remain historical reports; their application or control populations are not transferred to the current runtime. Full upstream compiler-lowering closure was not replayed.

## Reproducible static entry

`Function(entryRaw)()(IO, H)` invokes `replay_entry.js`. IO must read the specified whole Git blobs, and H must provide the established three-identity helper. The entry checks the full reviewer and sealed finding, performs 473 static checks over 25 whole selected files / 1,329,192 bytes, and requires byte-for-byte equality with the sealed finding. The entry was replayed successfully after sealing.

No Python or native process is started by this entry. It performs no Actions query, log or artifact request, reference mutation, full 64-unit source scan, native-runtime test, or memory/protocol test. The files under `derived/` are evidence of exact source transformations, not a newly activated toolchain or an independently qualified executable.
