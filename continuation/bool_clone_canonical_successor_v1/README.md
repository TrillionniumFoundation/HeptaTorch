# Restore canonical Bool clone semantics

The complete observed fixed-wheel run 51611027924 / job 159523032569 recorded all original 24 cases. All 19 Bool outputs contain 00 for zero and 01 for nonzero logical input bytes. The five other dtype regressions preserve their exact logical bytes. All input storage bytes and source versions remain unchanged, and all outputs have independent storage and version zero. The observation-only diagnostic keeps its 14 original raw-preservation assertion failures and numeric qualification false.

The original HIA function d66f99248e4b7d81b9d591f998e6b1a4f2d4ccb8 already contains the matching canonical Bool store. The previous candidate 48114d24925f7e37f9d2e368b69fb2b23deb943f removed six normalization instructions; that candidate was incorrect. This package restores the exact original function inside the current four-repair composition. It changes one complete function in the aggregate and scan3920v1_08, plus the manifest identities/count. The other 4,210 current aggregate functions, full Owner implementation, builder, 14 limits, all 22,177 external source callsites, and current client14 are unchanged.

## Complete data and contracts

The corrected aggregate is 14,593,404 bytes, Git blob 91b7f6b1e1ea7b0954983ea5cb8d7efcd5fddc7a, SHA256 c93649b184f5df750aabaedd8f1c8f0d5430fa1ae63ad9d965f701ab5e8c3c73. aggregate-parts.json preserves all 21 full parts; only part 7 changes. The original composed aggregate is 6fa07727fc7e885894116b6521361646363eee58. Full aggregate, unit, manifest, and function forward/inverse checks are retained.

The new reference preserves the original 24 inputs, one private child, 600-second child limit, all eleven provenance checks, exact process/environment identity, the explicit private cache, all48 before/result files, and complete stopped readback. It checks canonical Bool bytes and exact observed finite output layouts. Gap/broadcast/overlap cases use contiguous output; all other fixed cases retain their exact strides, including INT64_MAX singleton strides. No host JSON rounding is used for the original observations. The new bootstrap rereads the original observation and child files and reproduces the old14 assertion failures without changing those original files or transferring their qualification.

## SOURCE and native entrypoints

apply_repair.py uses --repository, --input, --input-sha256, --source, --client, and --output. The original fixed source70/client14 restoration is its input. It invokes the exact original joint calculation, materializes prior-composed/ and candidate/ source70, emits unchanged current client14/, and verifies the complete builder graph and original shift/divrem/geometry/Owner/client controls. Bool controls retain the original 304 observations and five mutants, with the correct canonical expectation.

reference_clone.py retains source/run/child/read modes. A newly successful full actual reference is required; the previous observation-only diagnostic is not accepted as a numerical reference.

Direct native run/read retain 24 primary clones, three malformed frame refusals, three immediate successful recoveries, 181 declared operations, 182 frames, and 363 complete Owner observations. Baseline mode now refers explicitly to the wrong current raw-store image and must exhibit exactly the known14 mismatches. Candidate mode requires all24 fixed actual reference results. The original source70 is not labeled defective. The new direct reader also retains the public reader's exact same-carrier raw/compressed/length guard.

Public native run/read retain four original high-rank fixtures times Tensor.clone/heptatorch.clone: eight real public calls, 42 frames, and 83 Owner observations per corrected image. The full24 reference remains mandatory. Raw opcode147 fixture creation is not public-constructor qualification. The public client candidate and its original502/7 SOURCE controls are unchanged.

## Execution boundary

All code in this publication is an executable candidate. Hosted source/hash/byte replays are not CPython, HIA, cold compilation, or new Torch execution. The new SOURCE/native results remain pending until the independent Actions caller completes. The caller will preserve the three cold images, all159 compiler/linker processes, all56 products per cold, two independent corrected images, all source/native populations, existing600/2040 deadlines, per-file64MiB/aggregate1GiB bounds, and one2MiB console budget.

All old inputs, failures, diagnostic qualification flags, refs, CI runs, and artifact/log sessions remain untouched by this package.
