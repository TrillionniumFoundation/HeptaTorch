# Backward inputs: exact DType fixture successor

## Actual failure and cause

The immutable capture for run 51652084446, job 159660345808, head 07814d7d07b583b34ae5320491bbcd0c49b0686c was reconstructed from all six terminal parts: 2,048,804 bytes, Git blob 6622db5376c88d9e4d7a8abc5333a2e71e0a3946, SHA256 b32bda898f4046521f6eac90aaa79eb0d8920b117c9787ed9ada1f6dcfb4e685. It contains 23 complete roles, no index-only role, and 22 missing downstream roles. No log, artifact, or storage request was made for this review.

The original complete SOURCE failure and stderr record the strict routing ValueError at source_controls.py line 340. They do **not** directly record the caught TypeError. The complete fixed sources explain that failure: input_observation's metadata mock calls int(DType.float32), while the actual DType inherits ordinary enum.Enum and has no __int__ or __index__. Its six protocol values are 0, 1, 2, 4, 7, and 8. input_observation catches TypeError and returns a raised outcome; the first positive routing guard then correctly rejects it before opcode 142.

This successor replaces exactly one expression with getattr(package, spec["dtype"]).value. The actual client, all HIA source, builder, manifest, finite case fixtures, and protocol predicates remain byte-identical. The mock's complete 16-word/128-byte opcode-13 result and five-word/40-byte physical 96/query6 result were checked against the complete actual metadata parser, including dtype widths, rank-zero count-one shape, requires_grad, incarnation, leaf, offset, storage and version fields.

## Preserved checks and new identities

The original 108 None controls and 64 selected-input controls still total 172, with all six public mutations, 21 typed HIA functions, and eight typed mutations. No routing assertion was removed or weakened. The original 35-case/48-backward plan and 28-case/46-backward plan remain fixed.

The original core and cold paths retain their historical bytes. The new SOURCE producer differs only in its explicit namespace; its input binds the one-line fixed control and recomputes the exact dependency total. The new cold wrapper keeps the same job, schema, output paths, SOURCE run/read APIs, counts and budgets. Its globals bind the new three core files and source adapter. The only additional controller literal is the exact core registry byte total, from 7,461,110 to 7,461,130.

Current dependency populations are:

- Core: 145 files, 78 Python files, 7,461,130 bytes.
- Cold input: 150 files, 82 Python files, 7,622,167 bytes.
- Workflow: 166 files, 94 Python files, 7,959,453 bytes.
- Checkout: 168 exact current paths and the unchanged 68 retained paths.

The preflight reads the actual full_file_bytes field and compiles every complete fixed Python body before project imports. It has no separately copied byte total. The same workflow path is updated; no additional workflow or schedule is introduced.

## Preserved execution limits and evidence

Recovery and cold supervision remain 2,040 seconds; the separate SOURCE run and stopped-read children remain 600 seconds each. Each cold build still uses the original 330-second builder and 120-second tool limits, all 14 original builder limits, 53 compilers plus one linker, all 57 products, 46 original object gates, and all 22,396 physical external relocations. Both complete product maps must agree. Complete reports retain 64 MiB bounds, process receipts 4 MiB, physical source reads their original bounds, and cold outputs 1 GiB.

The 45 console roles, their original order, original complete-or-index emitter, one shared 2 MiB console limit, and complete failure artifact retention are unchanged.

The known frozen e810/d570 ordered-retention difference is not repaired by this package. The separately owned ordered-client and operator-input-union successors must bind the new exact controls and core descriptors explicitly; they cannot inherit an old SOURCE or numerical pass.

## Review and publication

review_entry.js exposes runBackwardInputsDTypeFixtureEntry(IO,H). It replays all seven program routes and 13 complete literals forward and backward, verifies 79 unchanged complete functions, all three input transformations, the exact workflow rendering and checkout lists, every current runtime body, and the original failure evidence. The sealed result has 665 checks and 185 whole objects totaling 8,687,112 bytes; a second complete replay is byte-identical.

The independent source review by /root/source33_branch_recovery checked the complete Enum, aliases, metadata parser, and mock fields and found no definite new interface blocker. That is source review, not executed CPython.

The optional fresh tree scan stopped on a GitHub subtree GET error without retry. The current head/tree and all 11 frozen predecessor entry pins were verified first. Root must complete the final current-tree check before publication: 157 unchanged runtime files, ten new current paths including the new workflow input, and one exact existing workflow replacement.

All candidate programs are immutable blobs. Root alone writes refs and starts the new actual job. Actual successor CPython SOURCE, HIA compilation, relocations, Torch and native application results are pending; no previous image or numerical qualification transfers.
